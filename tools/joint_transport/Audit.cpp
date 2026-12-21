// Isolated joint smoke test. Initialize both maps before DDG4 creates workers.
#include <DD4hep/VolumeManager.h>
#include <DDG4/Factories.h>
#include <DDG4/Geant4Data.h>
#include <DDG4/Geant4EventAction.h>
#include <DDG4/Geant4HitCollection.h>
#include <DDG4/Geant4Mapping.h>
#include <DDG4/Geant4RunAction.h>
#include <DDG4/Geant4SteppingAction.h>
#include <G4Event.hh>
#include <G4Region.hh>
#include <G4ProductionCuts.hh>
#include <G4VPhysicalVolume.hh>
#include <G4Field.hh>
#include <G4FieldManager.hh>
#include <G4TransportationManager.hh>
#include <G4DynamicParticle.hh>
#include <cmath>
#include <G4HCofThisEvent.hh>
#include <G4LogicalVolumeStore.hh>
#include <G4ParticleTable.hh>
#include <G4ProcessManager.hh>
#include <G4Step.hh>
#include <G4SystemOfUnits.hh>
#include <G4Threading.hh>
#include <G4UserLimits.hh>
#include <G4VSensitiveDetector.hh>
#include <nlohmann/json.hpp>
#include <cstdlib>
#include <fstream>
#include <map>
#include <mutex>
#include <set>
#include <stdexcept>

namespace {
using json = nlohmann::json;
std::map<std::string,int> detectors, collections;
std::set<dd4hep::VolumeID> placed;
thread_local std::map<int,double> deposits;
std::string path(const std::string& file) {
  return std::string(std::getenv("JOINT_AUDIT")) + "/" + file;
}
void require(bool ok, const std::string& problem) {
  if (!ok) throw std::runtime_error(problem);
}
}

void initializeJointMaps() {
  require(G4Threading::G4GetThreadId()<0 && placed.empty(), "Expected one serial init");
  std::ifstream in(path("systems.json"));
  json systems;
  in >> systems;
  for (const auto& spec : systems) {
    detectors.emplace(spec.at("name").get<std::string>(), spec.at("id").get<int>());
    collections.emplace(spec.at("readout").get<std::string>(), spec.at("id").get<int>());
  }
  require(detectors.size()==systems.size() && collections.size()==systems.size(), "Duplicate system");
  const auto& mapping = dd4hep::sim::Geant4Mapping::instance();
  const auto g4 = mapping.volumeManager();
  const auto native = dd4hep::VolumeManager::getVolumeManager(mapping.detectorDescription());
  require(g4.isValid() && native.isValid(), "Missing volume manager");
  std::map<int,size_t> counts;
  for (const auto& entry : mapping.data().g4Paths) {
    const auto id = entry.second.volumeID;
    require(placed.insert(id).second, "Duplicate raw ID");
    const auto* context = native.lookupContext(id);
    require(context && context->volumePlacement().volume().isSensitive(), "Missing native context");
    ++counts[id & 31];
  }
  require(counts.size()==systems.size(), "Unexpected sensitive systems");
  for (const auto& spec : systems)
    require(counts.at(spec.at("id").get<int>())==spec.at("count").get<size_t>(), "Incomplete "+spec.at("name").get<std::string>());
  // The world has over 100 million physical nodes. Scanning each repeated
  // carrier subtree once per tracker material dominates production cut setup.
  // Retain the identical world cut object and all placements, but let Geant4
  // traverse each carrier template as a separate root in one shared region.
  size_t roots = 0;
  if (std::getenv("JOINT_REGION")) {
    auto* world = mapping.data().world();
    auto* parent = world->GetLogicalVolume()->GetRegion();
    require(parent && parent->GetProductionCuts(), "Missing world cuts");
    auto* group = new G4Region("JointHCALCarriers");
    group->SetProductionCuts(parent->GetProductionCuts());
    for (auto* lv : *G4LogicalVolumeStore::GetInstance()) {
      if (lv->GetName().find("HCAL")!=0) continue;
      for (size_t j=0; j<lv->GetNoDaughters(); ++j) {
        auto* child = lv->GetDaughter(j)->GetLogicalVolume();
        if (child->GetName().find("CompoundTiles")==std::string::npos) continue;
        require(lv->GetRegion()==parent,"Carrier already in another region");
        lv->SetRegion(group);
        group->AddRootLogicalVolume(lv);
        ++roots;
        break;
      }
    }
    require(roots>0, "No HCAL carrier templates");
    group->UsedInMassGeometry();
    group->SetWorld(world);
  }
  std::ofstream out(path("maps.json"));
  out << json{{"carrier_roots",roots}, {"placements",placed.size()}, {"counts",counts}} << '\n';
  out.close();
  require(bool(out), "Failed map audit");
}

namespace dd4hep::sim {
class JointRun : public Geant4RunAction {
public:
  JointRun(Geant4Context* c,const std::string& n):Geant4RunAction(c,n){}
  void begin(const G4Run*) override {
    static std::mutex lock;
    std::lock_guard<std::mutex> guard(lock);
    std::set<std::string> seen;
    auto* electron = G4ParticleTable::GetParticleTable()->FindParticle("e-");
    G4Track test(new G4DynamicParticle(electron,G4ThreeVector(1.,0.,0.),CLHEP::GeV),
                 0.,G4ThreeVector());
    std::set<G4FieldManager*> fields;
    fields.insert(G4TransportationManager::GetTransportationManager()->GetFieldManager());
    for (auto* v : *G4LogicalVolumeStore::GetInstance()) {
      if (v->GetFieldManager()) fields.insert(v->GetFieldManager());
      auto* sd = v->GetSensitiveDetector();
      if (!sd) continue;
      const std::string name = sd->GetName();
      seen.insert(name);
      require(detectors.count(name), "Unexpected detector "+name);
      // Keep the earlier calorimeter cap. Leave native tracker limits intact.
      if (detectors.at(name)>=10) {
        if (!v->GetUserLimits()) v->SetUserLimits(new G4UserLimits(5*CLHEP::mm));
        const auto current = v->GetUserLimits()->GetMaxAllowedStep(test);
        require(current>0. && current<=5*CLHEP::mm, "Unexpected native step limit");
      }
    }
    for (auto* manager : fields) {
      if (!manager || !manager->GetDetectorField()) continue;
      for (double x : {0.,850.,3000.}) for (double z : {-6000.,-3650.,0.,3650.,6000.}) {
        double pos[4] = {x*CLHEP::mm,0.,z*CLHEP::mm,0.}, field[24] = {};
        manager->GetDetectorField()->GetFieldValue(pos,field);
        for (int k=0;k<3;++k) require(field[k]==0., "Unexpected magnetic field");
      }
    }
    require(seen.size()==detectors.size(), "Missing sensitive detector");
    for (const char* name : {"e-","mu-","pi-"}) {
      auto* particle = G4ParticleTable::GetParticleTable()->FindParticle(name);
      auto* processes = particle->GetProcessManager()->GetProcessList();
      bool limiter = false;
      for (size_t i=0; i<processes->size(); ++i)
        limiter |= (*processes)[i]->GetProcessName()=="StepLimiter";
      require(limiter, "StepLimiter missing");
    }
  }
};

class JointSteps : public Geant4SteppingAction {
public:
  JointSteps(Geant4Context* c,const std::string& n):Geant4SteppingAction(c,n){}
  void operator()(const G4Step* step,G4SteppingManager*) override {
    auto* v = step->GetPreStepPoint()->GetPhysicalVolume();
    if (!v || step->GetTotalEnergyDeposit()<=0.) return;
    auto* sd = v->GetLogicalVolume()->GetSensitiveDetector();
    if (sd) deposits[detectors.at(sd->GetName())] += step->GetTotalEnergyDeposit()/CLHEP::GeV;
  }
};

class JointEvents : public Geant4EventAction {
  using json = nlohmann::json;
  std::ofstream stream;
  template<typename Hit> static void record(Hit* hit, int system, json& cells) {
    const auto id = static_cast<unsigned long long>(hit->cellID);
    require((id & (system<10 ? 31 : 255))==static_cast<unsigned>(system), "Bad cell system");
    if (system<10) {
      // Strip or pixel indices start after the sensitive placement fields.
      constexpr unsigned widths[] = {0,46,35,35,21,21,24,24};
      require(placed.count(id & ((1ULL<<widths[system])-1)), "Unplaced tracker sensor");
    }
    cells.push_back({id,hit->energyDeposit/CLHEP::GeV});
  }
public:
  JointEvents(Geant4Context* c,const std::string& n):Geant4EventAction(c,n){}
  void begin(const G4Event*) override {
    deposits.clear();
    if (!stream.is_open())
      stream.open(path("events-"+std::to_string(G4Threading::G4GetThreadId())+".jsonl"));
  }
  void end(const G4Event* event) override {
    auto* hc = event->GetHCofThisEvent();
    require(hc, "Missing hits");
    json rows = json::object();
    for (size_t i=0; i<hc->GetCapacity(); ++i) {
      auto* hits = dynamic_cast<Geant4HitCollection*>(hc->GetHC(i));
      if (!hits) continue;
      const std::string name = hits->GetName();
      require(collections.count(name) && !rows.contains(name), "Unexpected collection "+name);
      const int sid = collections.at(name);
      auto& row = rows[name];
      row = {{"steps_GeV",deposits[sid]}, {"cells",json::array()}};
      for (size_t j=0; j<hits->GetSize(); ++j) {
        auto* ptr = hits->hit(j).data();
        if (sid<10) record(static_cast<const Geant4Tracker::Hit*>(ptr),sid,row["cells"]);
        else record(static_cast<const Geant4Calorimeter::Hit*>(ptr),sid,row["cells"]);
      }
    }
    require(rows.size()==collections.size(), "Incomplete native collection set");
    stream << json{{"event",event->GetEventID()}, {"hits",rows}}.dump() << std::endl;
    require(bool(stream), "Failed native audit");
  }
};
}
DECLARE_GEANT4ACTION(JointRun)
DECLARE_GEANT4ACTION(JointEvents)
DECLARE_GEANT4ACTION(JointSteps)

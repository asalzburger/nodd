// Joint prototype material scan. Only transportation acts on the neutral geantino.
#include <DD4hep/Detector.h>
#include <DD4hep/VolumeManager.h>
#include <DDG4/Geant4Converter.h>
#include <DDG4/Geant4Mapping.h>
#include <G4Box.hh>
#include <G4Event.hh>
#include <G4Geantino.hh>
#include <G4LogicalVolumeStore.hh>
#include <G4MTRunManager.hh>
#include <G4ParticleGun.hh>
#include <G4ProductionCutsTable.hh>
#include <G4Region.hh>
#include <G4SDManager.hh>
#include <G4Step.hh>
#include <G4SystemOfUnits.hh>
#include <G4UserEventAction.hh>
#include <G4UserSteppingAction.hh>
#include <G4VUserActionInitialization.hh>
#include <G4VUserDetectorConstruction.hh>
#include <G4VUserPhysicsList.hh>
#include <G4VUserPrimaryGeneratorAction.hh>
#include <G4VSensitiveDetector.hh>
#include <TGeoManager.h>
#include <TSystem.h>
#include <nlohmann/json.hpp>
#include <algorithm>
#include <array>
#include <chrono>
#include <bit>
#include <cmath>
#include <fstream>
#include <iostream>
#include <map>
#include <memory>
#include <mutex>
#include <unordered_map>
#include <unordered_set>
#include <vector>

namespace {
using json = nlohmann::json;
using dd4hep::sim::Geant4Mapping;
using ID = dd4hep::VolumeID;

void require(bool ok, const std::string& reason) {
  if (!ok) throw std::runtime_error(reason);
}

enum Role { World, Bore, Wall, Sensors, Passive, Signals, EB, EE, HB, HS, HE, F1, Roles };
const std::array<std::string,Roles> names = {"world","bore","wall","sensors","passive","signals",
                                            "ecal_b","ecal_e","hcal_13","hcal_16","hcal_e","fcal"};
struct Layer {
  int system = -1, role = -1;
  bool sensitive = false;
  double invX = 0, invL = 0;
};
struct Budget {
  double x = 0, l = 0;
  void add(double ds, const Layer& v) { x += ds*v.invX; l += ds*v.invL; }
};
struct Row {
  Budget byRole[Roles], detector, before, signalsBefore;
  double first = 0, entrance = 0, wall = 0, length = 0, error = 0;
  double steps = 0, zeros = 0, mask = 0, sensitive = 0, exit = 0;
  Budget trackerBefore;
};
static_assert(std::endian::native==std::endian::little);
static_assert(sizeof(Row)==(2*Roles+18)*sizeof(double));
std::vector<Row> rows;
std::vector<G4ThreeVector> directions;
std::vector<Layer> layers;
std::unordered_set<ID> ids, crossed;
std::mutex lock;
std::chrono::steady_clock::time_point startTime;
double elapsed() {
  return std::chrono::duration<double>(std::chrono::steady_clock::now()-startTime).count();
}
json config, receipt;
G4ThreeVector half;
std::vector<G4LogicalVolume*> sensitiveLV;

int role(int id, bool active) {
  switch (id) {
    case -2: return World;
    case -1: return Bore;
    case 0: return Wall;
    case 10: return EB;
    case 11: return EE;
    case 13: return HB;
    case 16: return HS;
    case 14: return HE;
    case 15: return F1;
    case 17: return Signals;
    default:
      require(id >= 1 && id <= 7, "Unknown system");
      return active ? Sensors : Passive;
  }
}

// Resolve ownership before conversion flattens DD4hep assemblies. Each
// logical volume is visited once irrespective of the number of placements.
using Owners = std::unordered_map<const TGeoVolume*,int>;
void own(Owners& table, const TGeoVolume* v, int id) {
  require(v!=nullptr,"Missing detector volume");
  auto [it, fresh] = table.emplace(v,id);
  require(it->second==id, "Ambiguous ownership of "+std::string(v->GetName()));
  if (fresh)
    for (int i=0; i<v->GetNdaughters(); ++i) own(table,v->GetNode(i)->GetVolume(),id);
}

class Marker final : public G4VSensitiveDetector {
public:
  Marker(): G4VSensitiveDetector("BudgetMarker") {}
  G4bool ProcessHits(G4Step*, G4TouchableHistory*) override { return false; }
};

class Geometry final : public G4VUserDetectorConstruction {
public:
  G4VPhysicalVolume* Construct() override {
    auto& d = dd4hep::Detector::getInstance();
    d.fromXML(config.at("xml").get<std::string>());
    auto native = dd4hep::VolumeManager::getVolumeManager(d);
    Owners owners;
    std::map<int,size_t> expected, counts;
    for (const auto& s : config.at("systems")) {
      const int id = s.at("id");
      expected[id] = s.at("count");
      own(owners, d.detector(s.at("name").get<std::string>()).placement().volume().ptr(),id);
    }
    if (config.at("case")!="A") {
      own(owners,d.detector("BeamPipe").placement().volume().ptr(),0);
      own(owners,d.manager().FindVolumeFast("BeamPipe_bore"),-1);
    }
    if (config.at("case")=="C")
      own(owners,d.detector("TrackerPanelFixture").placement().volume().ptr(),17);
    owners.emplace(d.worldVolume().ptr(),-2);
    auto& mapping = Geant4Mapping::instance();
    dd4hep::sim::Geant4Converter converter(d,dd4hep::WARNING);
    mapping.attach(converter.create(d.world()).detach());
    auto* world = mapping.data().world();
    auto* box = dynamic_cast<G4Box*>(world->GetLogicalVolume()->GetSolid());
    require(box!=nullptr,"Expected a box world");
    half = {box->GetXHalfLength(),box->GetYHalfLength(),box->GetZHalfLength()};
    receipt["world_half_mm"] = {half.x(),half.y(),half.z()};
    require(mapping.volumeManager().isValid() && native.isValid(),"Missing volume manager");
    for (const auto& entry : mapping.data().g4Paths) {
      const ID id = entry.second.volumeID;
      const auto* ctx = native.lookupContext(id);
      require(ids.insert(id).second && ctx && ctx->volumePlacement().volume().isSensitive(),
              "Unresolved or duplicate placement");
      ++counts[id & 31];
    }
    require(counts==expected,"Incomplete physical placement map");
    receipt["placements"] = counts;
    std::vector<int> totals(Roles);
    for (auto& [v,logical] : mapping.data().g4Volumes) {
      if (!logical) continue;
      auto owner = owners.find(v.ptr());
      if (owner==owners.end()) throw std::runtime_error("No owner for "+std::string(v.name()));
      const int index = logical->GetInstanceID();
      if (layers.size()<=size_t(index)) layers.resize(index+1);
      Layer& a = layers[index];
      require(a.role<0,"Shared converted LV");
      a.system = owner->second;
      a.sensitive = v.isSensitive();
      a.role = role(a.system,a.sensitive);
      if (a.sensitive) sensitiveLV.push_back(logical);
      ++totals[a.role];
      auto* m=logical->GetMaterial();
      a.invX=1./m->GetRadlen();
      a.invL=1./m->GetNuclearInterLength();
      require(std::isfinite(a.invX) && a.invX>0 && std::isfinite(a.invL) && a.invL>0,
              "Invalid material length in "+std::string(v.name()));
      if (a.role==Wall) receipt["wall_lengths_mm"] = {1./a.invX,1./a.invL};
    }
    require(totals[World]==1 && totals[Signals]==(config.at("case")=="C" ? 392 : 0),
            "World or tracker signal ownership mismatch");
    receipt["logical_counts"] = totals;
    receipt["roles"] = names;
    // Keep the 124 repeated carrier trees out of unrelated material scans.
    // The only active process is transportation. No secondaries are produced.
    if (config.at("region").get<bool>()) {
      auto* region = new G4Region("BudgetHCALCarriers");
      region->SetProductionCuts(G4ProductionCutsTable::GetProductionCutsTable()->GetDefaultProductionCuts());
      int roots = 0;
      for (auto* lv : *G4LogicalVolumeStore::GetInstance()) {
        if (lv->GetName().find("HCAL")!=0) continue;
        for (size_t j=0; j<lv->GetNoDaughters(); ++j) {
          auto* child = lv->GetDaughter(j)->GetLogicalVolume();
          if (child->GetName().find("CompoundTiles")==std::string::npos) continue;
          region->AddRootLogicalVolume(lv);
          ++roots;
          break;
        }
      }
      require(roots==124,"Unexpected number of carrier templates");
      receipt["carrier_roots"] = roots;
    }
    std::cout << "Mapped " << ids.size() << " sensitive placements" << std::endl;
    return world;
  }
  void ConstructSDandField() override {
    auto* marker = new Marker;
    G4SDManager::GetSDMpointer()->AddNewDetector(marker);
    for (auto* lv : sensitiveLV) lv->SetSensitiveDetector(marker);
  }
};

class Transport final : public G4VUserPhysicsList {
  void ConstructParticle() override { G4Geantino::GeantinoDefinition(); }
  void ConstructProcess() override { AddTransportation(); }
  void SetCuts() override {}
};

class Source final : public G4VUserPrimaryGeneratorAction {
  G4ParticleGun gun{1};
public:
  Source() {
    gun.SetParticleDefinition(G4Geantino::Definition());
    gun.SetParticleEnergy(CLHEP::GeV);
    gun.SetParticlePosition({});
  }
  void GeneratePrimaries(G4Event* e) override {
    gun.SetParticleMomentumDirection(directions.at(e->GetEventID()));
    gun.GeneratePrimaryVertex(e);
  }
};

class Events final : public G4UserEventAction {
public:
  Row* row = nullptr;
  std::unordered_set<ID> seen;
  unsigned consecutiveZero = 0;
  G4ThreeVector dir;
  void BeginOfEventAction(const G4Event* event) override {
    const int id=event->GetEventID();
    row=&rows.at(id);
    dir=directions.at(id);
    require(!row->steps && event->GetNumberOfPrimaryVertex()==1,"Duplicate event or primary count");
    consecutiveZero=0;
    if (id%25000==0) {
      std::lock_guard<std::mutex> guard(lock);
      std::cout << "Geantino " << id << " at " << elapsed() << " s" << std::endl;
    }
  }
  void EndOfEventAction(const G4Event*) override {
    const double limit=std::min({half.x()/std::abs(dir.x()),half.y()/std::abs(dir.y()),
                                 half.z()/std::abs(dir.z())});
    row->error=std::abs(row->length-limit);
    require(row->exit==1 && row->error<1.e-4,"Missing exit or path mismatch");
  }
  ~Events() override {
    std::lock_guard<std::mutex> guard(lock);
    crossed.insert(seen.begin(),seen.end());
  }
};

class Observe final : public G4UserSteppingAction {
  Events& event;
public:
  explicit Observe(Events& e):event(e) {}
  void UserSteppingAction(const G4Step* step) override {
    auto& r=*event.row;
    auto* pre=step->GetPreStepPoint();
    auto* post=step->GetPostStepPoint();
    auto* track=step->GetTrack();
    if (!r.steps) {
      require(track->GetParentID()==0 && track->GetDefinition()==G4Geantino::Definition() &&
              pre->GetPosition().mag2()==0 && (pre->GetMomentumDirection()-event.dir).mag()<1.e-12,
              "Unexpected geantino");
    }
    const double ds=step->GetStepLength();
    if (!std::isfinite(ds) || ds<0 || ++r.steps>100000 || track->GetTrackID()!=1 ||
        step->GetTotalEnergyDeposit()!=0) throw std::runtime_error("Invalid step");
    if (post->GetStepStatus()==fWorldBoundary) {
      ++r.exit;
      require((post->GetPosition()-event.dir*(r.length+ds)).mag()<1.e-4,"Curved path");
    }
    if (ds==0) {
      ++r.zeros;
      if (++event.consecutiveZero>=10) throw std::runtime_error("Stuck geantino");
      return;
    }
    event.consecutiveZero=0;
    const auto* lv=pre->GetPhysicalVolume()->GetLogicalVolume();
    const Layer& a=layers.at(lv->GetInstanceID());
    if (a.role<0 || lv->GetMaterial()!=pre->GetMaterial()) throw std::runtime_error("Unknown pre-step material");
    if (a.sensitive) {
      const auto id=Geant4Mapping::instance().volumeManager().volumeID(pre->GetTouchable());
      if ((id & (a.system<10?31:255))!=ID(a.system) || !ids.count(id))
        throw std::runtime_error("Invalid sensitive address at "+std::string(lv->GetName()));
      event.seen.insert(id);
      ++r.sensitive;
      r.mask=double(unsigned(r.mask) | (1u<<a.system));
      if (!r.first && (a.role==EB || a.role==EE)) {
        r.first=a.system;
        r.entrance=r.length;
        r.before=r.detector;
        r.signalsBefore=r.byRole[Signals];
        for (int role : {Bore,Wall,Sensors,Passive}) {
          r.trackerBefore.x+=r.byRole[role].x;
          r.trackerBefore.l+=r.byRole[role].l;
        }
      }
    }
    r.byRole[a.role].add(ds,a);
    if (a.role!=World) r.detector.add(ds,a);
    if (a.role==Wall) r.wall+=ds;
    r.length+=ds;
  }
};

class Actions final : public G4VUserActionInitialization {
  void Build() const override {
    auto* events=new Events;
    SetUserAction(new Source);
    SetUserAction(events);
    SetUserAction(new Observe(*events));
  }
};
}

int main(int argc, char** argv) {
  try {
    require(argc==2,"Pass a JSON job");
    std::ifstream(argv[1]) >> config;
    for (auto& lib:config.at("libraries"))
      require(gSystem->Load(lib.get<std::string>().c_str())>=0,"Plugin load failed");
    std::ifstream in("directions.bin",std::ios::binary);
    const int n=config.at("events");
    directions.reserve(n);
    for (int i=0;i<n;++i) {
      double v[3];
      in.read(reinterpret_cast<char*>(v),sizeof(v));
      auto& u=directions.emplace_back(v[0],v[1],v[2]);
      require(bool(in) && std::abs(u.mag2()-1)<1.e-12,"Invalid unit vector");
    }
    rows.resize(n);
    const int threads=config.at("threads");
    std::unique_ptr<G4RunManager> run;
    if (threads==1) run=std::make_unique<G4RunManager>();
    else {
      auto mt=std::make_unique<G4MTRunManager>();
      mt->SetNumberOfThreads(threads);
      mt->SetEventModulo(100);
      run=std::move(mt);
    }
    CLHEP::HepRandom::setTheSeed(21261221);
    run->SetUserInitialization(new Geometry);
    run->SetUserInitialization(new Transport);
    run->SetUserInitialization(new Actions);
    startTime=std::chrono::steady_clock::now();
    run->Initialize();
    receipt["initialize_s"]=elapsed();
    run->BeamOn(n);
    receipt["beam_end_s"]=elapsed();
    run.reset();
    for (const auto& row : rows) require(row.exit==1,"Missing ray");
    std::map<int,int> distinct;
    for (auto id:crossed) ++distinct[id & 31];
    receipt["distinct_sensitive"]=distinct;
    receipt["events"]=n;
    receipt["threads"]=threads;
    std::ofstream out("budget.bin",std::ios::binary);
    out.write(reinterpret_cast<const char*>(rows.data()), rows.size()*sizeof(Row));
    out.close();
    require(bool(out),"Short budget write");
    std::ofstream summary("scan.json");
    summary<<receipt.dump(2)<<'\n';
    summary.close();
    require(bool(summary),"Short receipt write");
    return 0;
  } catch (const std::exception& e) {
    std::cerr << "Material scan failed: " << e.what() << std::endl;
    return 1;
  }
}

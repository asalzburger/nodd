// Combined prototype, adapted from lar_response and hcal_response. worker audit. Explicit NODD_COMBINED_MAX_STEP_MM controls any cap.
// Raw deposited energy only; no charge, drift, shaping or electronics response.
#include <DDG4/Factories.h>
#include <DDG4/Geant4Mapping.h>
#include <DD4hep/VolumeManager.h>
#include <DDG4/Geant4RunAction.h>
#include <G4LogicalVolumeStore.hh>
#include <G4VSensitiveDetector.hh>
#include <G4UserLimits.hh>
#include <G4Track.hh>
#include <G4DynamicParticle.hh>
#include <G4Material.hh>
#include <G4Element.hh>
#include <G4IonisParamMat.hh>
#include <G4RegionStore.hh>
#include <G4ProductionCuts.hh>
#include <G4TransportationManager.hh>
#include <G4FieldManager.hh>
#include <G4Field.hh>
#include <G4ParticleTable.hh>
#include <G4ProcessManager.hh>
#include <G4VProcess.hh>
#include <G4SystemOfUnits.hh>
#include <G4Threading.hh>
#include <G4Run.hh>
#include <Randomize.hh>
#include <nlohmann/json.hpp>
#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <chrono>
#include <iostream>
#include <filesystem>
#include <fstream>
#include <mutex>
#include <set>
#include <map>
#include <limits>
#include <stdexcept>

namespace {
bool combinedMapsInitializedSerially = false;
}

// Invoked by the main-kernel initialization callback before worker creation.
// Lazy native lookup creation in a first worker hit otherwise races in DDG4.
void initializeCombinedResponseMaps(const std::string& directory, unsigned long expectedRawIDs) {
  const auto start=std::chrono::steady_clock::now();
  const int thread=G4Threading::G4GetThreadId();
  if(thread>=0 || combinedMapsInitializedSerially)
    throw std::runtime_error("Calorimeter maps must initialize once on the main thread");
  const std::string path=directory+"/maps-initialized.json";
  if(std::filesystem::exists(path))throw std::runtime_error("Refusing map-audit overwrite");
  const auto& mapping=dd4hep::sim::Geant4Mapping::instance();
  std::cout << "COMBINED_RESPONSE_G4_MAP_BEGIN" << std::endl;
  const auto g4=mapping.volumeManager();
  std::cout << "COMBINED_RESPONSE_NATIVE_MAP_BEGIN" << std::endl;
  const auto native=dd4hep::VolumeManager::getVolumeManager(mapping.detectorDescription());
  if(!g4.isValid()||!native.isValid())throw std::runtime_error("Invalid calorimeter volume manager");
  std::set<dd4hep::VolumeID> ids;
  std::map<int,unsigned long> counts;
  for(const auto& entry:mapping.data().g4Paths) {
    const auto id=entry.second.volumeID;
    ++counts[id&255];
    if(!ids.insert(id).second)
      throw std::runtime_error("Unexpected/duplicate serial calorimeter raw volume ID");
    const auto* context=native.lookupContext(id);
    if(!context||!context->volumePlacement().volume().isSensitive())
      throw std::runtime_error("Missing serial calorimeter native context");
  }
  if(counts.size()!=5 || counts[10]!=27456 || counts[11]!=9856 ||
     counts[13]!=245616 || counts[14]!=110880 || counts[15]!=expectedRawIDs ||
     ids.size()!=393808+expectedRawIDs)
    throw std::runtime_error("Incomplete serial calorimeter volume maps");
  nlohmann::json record={{"status","PASS"},{"thread_id",thread},
    {"raw_sensitive_ids",ids.size()},{"native_contexts_checked",ids.size()},
    {"forward_ids",expectedRawIDs},{"counts",counts},
    {"scope","both volume managers and all raw contexts initialized serially before workers"},
    {"seconds",std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()}};
  std::ofstream stream(path);stream<<record.dump(2)<<'\n';stream.close();
  if(!stream)throw std::runtime_error("Cannot write serial map audit");
  combinedMapsInitializedSerially=true;
  std::cout << "COMBINED_RESPONSE_MAPS_READY" << std::endl;
}

namespace dd4hep::sim {
class nODDCombinedResponseAudit : public Geant4RunAction {
  nlohmann::json m_record;
  std::string m_file;
  void save() {
    const std::string tmp=m_file+".tmp";
    std::ofstream output(tmp);
    output << m_record.dump(2) << '\n'; output.close();
    if(!output) throw std::runtime_error("Cannot write worker audit");
    std::filesystem::rename(tmp,m_file);
  }
public:
  nODDCombinedResponseAudit(dd4hep::sim::Geant4Context* context,const std::string& name)
    : Geant4RunAction(context,name) {}
  void begin(const G4Run* run) override {
    using nlohmann::json;
    const int worker=G4Threading::G4GetThreadId();
    if(!combinedMapsInitializedSerially)throw std::runtime_error("Serial Calorimeter map initialization missing");
    const char* directory=std::getenv("NODD_COMBINED_AUDIT");
    if(!directory) throw std::runtime_error("NODD_COMBINED_AUDIT unset");
    m_file=std::string(directory)+"/worker-"+std::to_string(worker)+".json";
    if(std::filesystem::exists(m_file)) throw std::runtime_error("Refusing worker audit overwrite");
    m_record={{"thread_id",worker},{"run_id",run->GetRunID()},
              {"status","initialized"},{"scope","native worker begin/end-run audit"},{"maps_initialized_serially",true}};
    // User limits are shared geometry data. Serialize first installation and
    // all inspections before any audited worker begins tracking.
    static std::mutex limitsMutex;
    std::lock_guard<std::mutex> guard(limitsMutex);
    const char* stepText=std::getenv("NODD_COMBINED_MAX_STEP_MM");
    if(!stepText)throw std::runtime_error("Explicit NODD_COMBINED_MAX_STEP_MM unset");
    const double cap=std::stod(stepText);
    if(!std::isfinite(cap)||cap<0.)throw std::runtime_error("Invalid explicit calorimeter step cap");
    m_record["requested_max_step_mm"]=cap;
    m_record["step_policy"]=cap==0.?"native unmodified":"explicit common numeric cap; preserve smaller native limits";
    // Geometry and user limits can be shared by workers. Remember pre-install
    // values once so later workers do not mistake the installed cap for native.
    static std::map<const G4LogicalVolume*,json> installation;
    auto* electron=G4ParticleTable::GetParticleTable()->FindParticle("e-");
    G4Track track(new G4DynamicParticle(electron,G4ThreeVector(1.,0.,0.),CLHEP::GeV),0.,G4ThreeVector());
    std::set<G4FieldManager*> fields;
    fields.insert(G4TransportationManager::GetTransportationManager()->GetFieldManager());
    std::set<std::string> roles;
    auto& sensitive=m_record["sensitive_calo"];sensitive=json::object();
    for(auto* volume:*G4LogicalVolumeStore::GetInstance()) {
      if(volume->GetFieldManager()) fields.insert(volume->GetFieldManager());
      auto* sd=volume->GetSensitiveDetector();if(!sd)continue;
      const std::string name=sd->GetName();
      roles.insert(name);
      auto* material=volume->GetMaterial();
      const double density=name=="FCAL"?2.2:(name.rfind("HCAL",0)==0?1.06:1.396);
      if(std::abs(material->GetDensity()/(CLHEP::g/CLHEP::cm3)-density)>1e-8)
        throw std::runtime_error("Unexpected sensitive density for "+name);
      if(!installation.count(volume)) {
        auto* prior=volume->GetUserLimits();
        const double native=prior?prior->GetMaxAllowedStep(track)/CLHEP::mm:std::numeric_limits<double>::infinity();
        const bool apply=cap>0. && native>cap;
        if(apply) {
          auto* limits=prior?new G4UserLimits(*prior):new G4UserLimits();
          limits->SetMaxAllowedStep(cap*CLHEP::mm);volume->SetUserLimits(limits);
        }
        auto* effective=volume->GetUserLimits();
        const double step=effective?effective->GetMaxAllowedStep(track)/CLHEP::mm:std::numeric_limits<double>::infinity();
        installation[volume]={{"name",std::string(volume->GetName())},
          {"material",std::string(material->GetName())},{"density_g_cm3",material->GetDensity()/(CLHEP::g/CLHEP::cm3)},
          {"native_max_step_mm",std::isfinite(native)&&native<1e300?json(native):json(nullptr)},
          {"max_step_mm",std::isfinite(step)&&step<1e300?json(step):json(nullptr)},
          {"numeric_cap_applied",apply},
          {"Birks_mm_per_MeV",material->GetIonisation()->GetBirksConstant()/(CLHEP::mm/CLHEP::MeV)}};
      }
      if(sensitive[name].is_null())sensitive[name]={{"logical_volumes",0},{"volumes",json::array()}};
      sensitive[name]["logical_volumes"]=sensitive[name]["logical_volumes"].get<int>()+1;
      sensitive[name]["volumes"].push_back(installation.at(volume));
    }
    if(roles!=std::set<std::string>{"LArBarrel","LArEndcaps","HCALBarrel","HCALEndcaps","FCAL"})throw std::runtime_error("Five calorimeter SDs must be present");
    double maxField=0.;
    for(auto* manager:fields)if(manager&&manager->GetDetectorField())
      for(double x:{0.,1500.,3000.})for(double z:{-5900.,-5460.,-3950.,0.,3950.,5460.,5900.}){
        double position[4]={x*CLHEP::mm,123.*CLHEP::mm,z*CLHEP::mm,0.},value[24]={};
        manager->GetDetectorField()->GetFieldValue(position,value);
        for(int i=0;i<3;++i)maxField=std::max(maxField,std::abs(value[i]/CLHEP::tesla));
      }
    if(maxField!=0.)throw std::runtime_error("Unexpected magnetic field");
    m_record["maximum_abs_magnetic_field_tesla"]=maxField;
    m_record["region_cuts"]=json::array();
    for(auto* region:*G4RegionStore::GetInstance()){
      auto* cuts=region->GetProductionCuts();json values=json::array();
      if(cuts)for(int i=0;i<4;++i)values.push_back(cuts->GetProductionCut(i)/CLHEP::mm);
      m_record["region_cuts"].push_back({{"name",std::string(region->GetName())},{"mm",values}});
    }
    for(const std::string name:{"e-","e+","gamma","pi-"}){
      auto* p=G4ParticleTable::GetParticleTable()->FindParticle(name);
      auto* list=p->GetProcessManager()->GetProcessList();json names=json::array();bool limiter=false;
      for(std::size_t i=0;i<list->size();++i){const std::string process=(*list)[i]->GetProcessName();names.push_back(process);limiter=limiter||process=="StepLimiter";}
      m_record["processes"][name]=names;
      if(name!="gamma"&&!limiter)throw std::runtime_error("StepLimiter absent on charged particles");
    }
    auto* engine=G4Random::getTheEngine();
    m_record["rng_engine"]=engine->name();m_record["begin_run_rng_seed"]=engine->getSeed();
    save();
  }
  void end(const G4Run* run) override {
    m_record["events"]=run->GetNumberOfEvent();m_record["status"]="complete";save();
  }
};
}
DECLARE_GEANT4ACTION(nODDCombinedResponseAudit)



// Independent positive sensitive-step deposit observer. No changes to hits,
// track state, cuts, particle weights or sensitive-detector decisions.
#include <DDG4/Geant4EventAction.h>
#include <DDG4/Geant4SteppingAction.h>
#include <DDG4/Geant4HitCollection.h>
#include <DDG4/Geant4Data.h>
#include <G4Event.hh>
#include <G4Step.hh>
#include <G4StepPoint.hh>
#include <G4HCofThisEvent.hh>
#include <G4VPhysicalVolume.hh>
#include <array>

namespace {
struct CombinedObservedEvent {
  int event=-1;
  double allDeposit=0.,escapedKinetic=0.;
  unsigned long steps=0;
  std::array<double,5> deposits{};
  nlohmann::json firstInelastic=nullptr;
};
thread_local CombinedObservedEvent caloEvent;
}
namespace dd4hep::sim {
class nODDCombinedStepObserver : public Geant4SteppingAction {
public:
  nODDCombinedStepObserver(Geant4Context* c,const std::string& n):Geant4SteppingAction(c,n){}
  void operator()(const G4Step* step,G4SteppingManager*) override {
    const auto* pre=step->GetPreStepPoint();const auto* post=step->GetPostStepPoint();
    const auto* volume=pre->GetPhysicalVolume();
    const double energy=step->GetTotalEnergyDeposit();
    caloEvent.allDeposit+=energy;
    if(volume && volume->GetLogicalVolume()->GetSensitiveDetector() && energy>0.) {
      const auto name=volume->GetLogicalVolume()->GetSensitiveDetector()->GetName();
      const int role=name=="LArBarrel"?0:name=="LArEndcaps"?1:name=="HCALBarrel"?2:name=="HCALEndcaps"?3:name=="FCAL"?4:-1;
      if(role<0)throw std::runtime_error("Unexpected sensitive step outside calorimeters");

      caloEvent.deposits[role]+=energy;++caloEvent.steps;
    }
    if(post->GetStepStatus()==fWorldBoundary)
      caloEvent.escapedKinetic+=post->GetKineticEnergy();
    const auto* process=post->GetProcessDefinedStep();
    if(caloEvent.firstInelastic.is_null() && step->GetTrack()->GetTrackID()==1 && process &&
       std::string(process->GetProcessName()).find("Inelastic")!=std::string::npos) {
      const auto p=post->GetPosition();
      caloEvent.firstInelastic={p.x()/CLHEP::mm,p.y()/CLHEP::mm,p.z()/CLHEP::mm};
    }
  }
};
class nODDCombinedObserver : public Geant4EventAction {
  std::ofstream m_stream;
public:
  nODDCombinedObserver(Geant4Context* c,const std::string& n):Geant4EventAction(c,n){}
  void begin(const G4Event* event) override {
    caloEvent=CombinedObservedEvent{};caloEvent.event=event->GetEventID();
    if(!m_stream.is_open()) {
      const char* directory=std::getenv("NODD_COMBINED_AUDIT");
      if(!directory)throw std::runtime_error("NODD_COMBINED_AUDIT unset");
      const auto path=std::string(directory)+"/events-"+std::to_string(G4Threading::G4GetThreadId())+".jsonl";
      if(std::filesystem::exists(path))throw std::runtime_error("Refusing observer overwrite");
      m_stream.open(path);
      if(!m_stream)throw std::runtime_error("Cannot open combined observer");
    }
  }
  void end(const G4Event* event) override {
    if(caloEvent.event!=event->GetEventID())throw std::runtime_error("combined event observer mismatch");
    std::array<double,5> sums{};std::array<double,60> layers{};
    std::array<unsigned long,5> counts{};std::array<bool,5> present{};
    auto* container=event->GetHCofThisEvent();
    if(!container)throw std::runtime_error("No native HCAL hit container");
    for(std::size_t i=0;i<container->GetCapacity();++i) {
      auto* hits=dynamic_cast<Geant4HitCollection*>(container->GetHC(i));
      if(!hits)continue;
      const auto name=hits->GetName();
      const int role=name=="LArBarrelHits"?0:name=="LArEndcapHits"?1:name=="HCALBarrelHits"?2:name=="HCALEndcapHits"?3:name=="FCALHits"?4:-1;
      if(role<0)throw std::runtime_error("Unexpected native hit collection: "+name);
      if(present[role])throw std::runtime_error("Duplicate native collection");
      present[role]=true;
      for(std::size_t j=0;j<hits->GetSize();++j) {
        const auto* hit=static_cast<const Geant4Calorimeter::Hit*>(hits->hit(j).data());
        constexpr unsigned systems[]={10,11,13,14,15};
        if((hit->cellID&255)!=systems[role])throw std::runtime_error("Wrong hit system");
        if(role==2 || role==3) {
          const int layer=(hit->cellID>>14)&63;
          if(layer>=60)throw std::runtime_error("Native HCAL layer outside design");
          layers[layer]+=hit->energyDeposit/CLHEP::GeV;
        }
        sums[role]+=hit->energyDeposit/CLHEP::GeV;
        ++counts[role];
      }
    }
    for(int i=0;i<5;++i) {
      if(!present[i])throw std::runtime_error("Missing native collection");
      caloEvent.deposits[i]/=CLHEP::GeV;
    }
    const nlohmann::json record={{"event",event->GetEventID()},
      {"thread_id",G4Threading::G4GetThreadId()},
      {"total_deposit_GeV",caloEvent.allDeposit/CLHEP::GeV},
      {"step_energies_GeV",caloEvent.deposits},
      {"native_hit_energies_GeV",sums},
      {"native_hit_counts",counts},{"positive_sensitive_steps",caloEvent.steps},
      {"layer_energies_GeV",layers},
      {"world_escape_kinetic_GeV",caloEvent.escapedKinetic/CLHEP::GeV},
      {"first_primary_inelastic_position_mm",caloEvent.firstInelastic}};
    m_stream<<record.dump()<<'\n';m_stream.flush();
    if(!m_stream)throw std::runtime_error("Cannot write combined observer");
  }
};
}
DECLARE_GEANT4ACTION(nODDCombinedStepObserver)
DECLARE_GEANT4ACTION(nODDCombinedObserver)

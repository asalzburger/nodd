// DES039 isolated PROTOTYPE. Independently observe every positive quartz step,
// close by physical fibre to native hit and retained EDM4hep readback.
#include <DDG4/Factories.h>
#include <DDG4/Geant4Mapping.h>
#include <DDG4/Geant4VolumeManager.h>
#include <DDG4/Geant4RunAction.h>
#include <DDG4/Geant4EventAction.h>
#include <DDG4/Geant4SteppingAction.h>
#include <DDG4/Geant4HitCollection.h>
#include <DDG4/Geant4Data.h>
#include <DD4hep/VolumeManager.h>
#include <G4LogicalVolumeStore.hh>
#include <G4VSensitiveDetector.hh>
#include <G4UserLimits.hh>
#include <G4Track.hh>
#include <G4DynamicParticle.hh>
#include <G4Material.hh>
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
#include <G4Event.hh>
#include <G4Step.hh>
#include <G4StepPoint.hh>
#include <G4HCofThisEvent.hh>
#include <G4TouchableHistory.hh>
#include <G4OpticalPhoton.hh>
#include <G4Tubs.hh>
#include <G4UImanager.hh>
#include <G4UIcommandTree.hh>
#include <G4UIcommand.hh>
#include <Randomize.hh>
#include <nlohmann/json.hpp>
#include <array>
#include <algorithm>
#include <cfenv>
#include <cmath>
#include <cstdlib>
#include <chrono>
#include <filesystem>
#include <fstream>
#include <map>
#include <mutex>
#include <random>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <limits>
#include <vector>

namespace {
using Json=nlohmann::json;
using ID=dd4hep::VolumeID;
struct Cell {std::array<double,3> centre;int side,population;};
std::map<ID,Cell> fcalCells;
bool fcalMapsReady=false;
Json readExpected() {
  const char* path=std::getenv("NODD_FCAL_EXPECTED_GEOMETRY");
  if(!path)throw std::runtime_error("FCAL expected geometry missing");
  std::ifstream input(path);Json j;input>>j;
  if(!input)throw std::runtime_error("Cannot read FCAL expected geometry");return j;
}
void checkID(ID id) {
  if((id>>40)||((id>>32)&255)!=10||((id>>30)&3)<1||((id>>30)&3)>2||((id>>24)&3)>2||((id>>22)&1))
    throw std::runtime_error("Noncanonical common-body FCAL ID");
}
Json checkConverted(const Json& expected) {
  std::map<std::string,std::pair<double,double>> shapes;
  for(const auto& c:expected.at("cells")) {
    const std::string name=c.at("population").get<int>()?"FCALCore_short_silica":"FCALCore_long_silica";
    const std::pair<double,double> dims{c.at("radius_mm"),c.at("length_mm")};
    if(shapes.count(name)&&shapes.at(name)!=dims)throw std::runtime_error("Inconsistent quartz primitive dimensions");
    shapes[name]=dims;
  }
  std::set<std::string> seen;Json rows=Json::array();
  std::mt19937_64 random(390050);std::uniform_real_distribution<double> uniform(-1.15,1.15);
  for(auto* volume:*G4LogicalVolumeStore::GetInstance()) {
    const std::string name=volume->GetName();auto it=shapes.find(name);if(it==shapes.end())continue;
    if(!seen.insert(name).second)throw std::runtime_error("Duplicate converted quartz logical volume");
    auto* tube=dynamic_cast<G4Tubs*>(volume->GetSolid());
    const double r=it->second.first,z=it->second.second/2.;
    if(!tube||std::abs(tube->GetInnerRadius()/CLHEP::mm)>1e-12||
       std::abs(tube->GetOuterRadius()/CLHEP::mm-r)>1e-10||
       std::abs(tube->GetZHalfLength()/CLHEP::mm-z)>1e-9||
       std::abs(tube->GetDeltaPhiAngle()-2.*std::acos(-1.))>1e-12)
      throw std::runtime_error("Converted quartz tube differs from original physical core");
    unsigned long probes=0,mismatch=0;
    for(int i=0;i<12000;++i) {
      const G4ThreeVector p(uniform(random)*r,uniform(random)*r,uniform(random)*z);
      const bool analytic=p.perp2()<r*r&&std::abs(p.z())<z;
      const auto actual=tube->Inside(p*CLHEP::mm);
      if(actual!=kSurface&&((actual==kInside)!=analytic))++mismatch;
      ++probes;
    }
    rows.push_back({{"volume",name},{"radius_mm",r},{"length_mm",2*z},{"probes",probes},{"mismatches",mismatch}});
    if(mismatch)throw std::runtime_error("Converted quartz membership differs");
  }
  if(seen.size()!=shapes.size())throw std::runtime_error("Missing converted quartz primitive");
  return {{"status","PASS"},{"solids",rows},{"scope","Actual converted G4Tubs dimensions and finite membership versus frozen original quartz cylinders"}};
}
}

void initializeFCALResponseMaps(const std::string& directory,unsigned long expectedRawIDs) {
  if(G4Threading::G4GetThreadId()>=0||fcalMapsReady)throw std::runtime_error("FCAL maps require once-only serial initialization");
  const auto start=std::chrono::steady_clock::now();const auto expected=readExpected();
  if(expected.at("raw_sensitive_ids").get<unsigned long>()!=expectedRawIDs||expectedRawIDs==0)
    throw std::runtime_error("FCAL raw context contract differs");
  for(const auto& c:expected.at("cells")) {
    const ID id=c.at("cell_id");checkID(id);Cell cell{{c.at("centre_mm").at(0),c.at("centre_mm").at(1),c.at("centre_mm").at(2)},c.at("side"),c.at("population")};
    if(!fcalCells.emplace(id,cell).second)throw std::runtime_error("Duplicate expected FCAL cell");
  }
  auto& mapping=dd4hep::sim::Geant4Mapping::instance();
  const auto g4=mapping.volumeManager();const auto native=dd4hep::VolumeManager::getVolumeManager(mapping.detectorDescription());
  if(!g4.isValid()||!native.isValid())throw std::runtime_error("Invalid FCAL volume maps");
  const auto converted=checkConverted(expected);
  std::set<ID> ids;double maximum=0.;
  for(const auto& entry:mapping.data().g4Paths) {
    const ID id=entry.second.volumeID;checkID(id);
    if(!ids.insert(id).second||!fcalCells.count(id))throw std::runtime_error("Unexpected/duplicate FCAL map ID");
    const auto* context=native.lookupContext(id);
    if(!context||!context->volumePlacement().volume().isSensitive())throw std::runtime_error("Missing native FCAL context");
    const auto centre=context->localToWorld(dd4hep::Position(0,0,0));
    const auto& ref=fcalCells.at(id).centre;
    const double error=std::max({std::abs(centre.X()/dd4hep::mm-ref[0]),std::abs(centre.Y()/dd4hep::mm-ref[1]),std::abs(centre.Z()/dd4hep::mm-ref[2])});
    maximum=std::max(maximum,error);
    if(error>1e-7)throw std::runtime_error("Native FCAL context centre differs from physical fibre");
  }
  if(ids.size()!=expectedRawIDs||ids.size()!=fcalCells.size())throw std::runtime_error("Incomplete FCAL context maps");
  for(const auto& name:{"maps-initialized.json","converted-solids.json"})if(std::filesystem::exists(directory+"/"+name))throw std::runtime_error("Refusing FCAL map-audit overwrite");
  std::ofstream cs(directory+"/converted-solids.json");cs<<converted.dump(2)<<'\n';cs.close();if(!cs)throw std::runtime_error("Cannot write converted-solid audit");
  const Json record={{"status","PASS"},{"thread_id",G4Threading::G4GetThreadId()},
    {"raw_sensitive_ids",ids.size()},{"native_contexts_checked",ids.size()},
    {"maximum_context_centre_error_mm",maximum},{"scope","Both maps and every physical quartz-core context initialized on master before workers"},
    {"seconds",std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()}};
  std::ofstream stream(directory+"/maps-initialized.json");stream<<record.dump(2)<<'\n';stream.close();if(!stream)throw std::runtime_error("Cannot write FCAL map audit");
  fcalMapsReady=true;
}

namespace dd4hep::sim {
class nODDFCALResponseAudit : public Geant4RunAction {
  Json m_record;std::string m_file;
  void save(){std::ofstream o(m_file+".tmp");o<<m_record.dump(2)<<'\n';o.close();if(!o)throw std::runtime_error("Cannot write FCAL worker audit");std::filesystem::rename(m_file+".tmp",m_file);}
public:
  nODDFCALResponseAudit(Geant4Context* c,const std::string& n):Geant4RunAction(c,n){}
  void begin(const G4Run* run) override {
    if(!fcalMapsReady)throw std::runtime_error("FCAL maps not initialized serially");
    const char* dir=std::getenv("NODD_FCAL_AUDIT");if(!dir)throw std::runtime_error("FCAL audit directory missing");
    m_file=std::string(dir)+"/worker-"+std::to_string(G4Threading::G4GetThreadId())+".json";
    if(std::filesystem::exists(m_file))throw std::runtime_error("Refusing FCAL worker overwrite");
    const char* capText=std::getenv("NODD_FCAL_MAX_STEP_MM");if(!capText)throw std::runtime_error("Explicit FCAL max step missing");
    const double cap=std::stod(capText);
    if(!std::isfinite(cap)||cap<0.)throw std::runtime_error("Invalid FCAL step cap");
    m_record={{"thread_id",G4Threading::G4GetThreadId()},{"run_id",run->GetRunID()},{"status","initialized"},{"maps_initialized_serially",true},{"requested_max_step_mm",cap}};
    static std::mutex mutex;std::lock_guard<std::mutex> lock(mutex);
    static std::map<const G4LogicalVolume*,Json> installed;
    auto* electron=G4ParticleTable::GetParticleTable()->FindParticle("e-");G4Track track(new G4DynamicParticle(electron,G4ThreeVector(1,0,0),CLHEP::GeV),0.,G4ThreeVector());
    std::set<G4FieldManager*> fields{G4TransportationManager::GetTransportationManager()->GetFieldManager()};
    Json active=Json::array();
    for(auto* lv:*G4LogicalVolumeStore::GetInstance()) {
      if(lv->GetFieldManager())fields.insert(lv->GetFieldManager());
      if(!lv->GetSensitiveDetector())continue;
      if(lv->GetSensitiveDetector()->GetName()!="FCAL")throw std::runtime_error("Foreign sensitive detector in FCAL-only run");
      const auto* material=lv->GetMaterial();
      if(std::string(material->GetName()).find("fused_silica")==std::string::npos||std::abs(material->GetDensity()/(CLHEP::g/CLHEP::cm3)-2.2)>1e-8||material->GetIonisation()->GetBirksConstant()!=0.)
        throw std::runtime_error("FCAL sensitive material/Birks differs");
      if(!installed.count(lv)) {
        auto* prior=lv->GetUserLimits();const double original=prior?prior->GetMaxAllowedStep(track)/CLHEP::mm:std::numeric_limits<double>::infinity();
        if(cap>0&&original>cap){auto* limits=prior?new G4UserLimits(*prior):new G4UserLimits();limits->SetMaxAllowedStep(cap*CLHEP::mm);lv->SetUserLimits(limits);}
        auto* limits=lv->GetUserLimits();const double value=limits?limits->GetMaxAllowedStep(track)/CLHEP::mm:std::numeric_limits<double>::infinity();
        installed[lv]={{"name",std::string(lv->GetName())},{"material",std::string(material->GetName())},{"density_g_cm3",material->GetDensity()/(CLHEP::g/CLHEP::cm3)},
          {"native_max_step_mm",std::isfinite(original)&&original<1e300?Json(original):Json(nullptr)},
          {"max_step_mm",std::isfinite(value)&&value<1e300?Json(value):Json(nullptr)},
          {"Birks_mm_per_MeV",material->GetIonisation()->GetBirksConstant()/(CLHEP::mm/CLHEP::MeV)}};
      }
      auto row=installed.at(lv);row["region_name"]=std::string(lv->GetRegion()->GetName());
      row["region_cuts_mm"]=Json::array();if(auto* cuts=lv->GetRegion()->GetProductionCuts())for(int i=0;i<4;++i)row["region_cuts_mm"].push_back(cuts->GetProductionCut(i)/CLHEP::mm);
      active.push_back(row);
    }
    if(active.size()!=2)throw std::runtime_error("FCAL requires exactly long/short quartz logical sensitive volumes");
    m_record["sensitive_fcal"]=active;double maxField=0.;
    for(auto* fm:fields)if(fm&&fm->GetDetectorField())for(double z:{-8055.,-6650.,-4850.,0.,4850.,6650.,8055.})for(double x:{0.,100.,290.}){
      double pos[4]={x*CLHEP::mm,33.*CLHEP::mm,z*CLHEP::mm,0.},value[24]={};fm->GetDetectorField()->GetFieldValue(pos,value);
      for(int i=0;i<3;++i)maxField=std::max(maxField,std::abs(value[i]/CLHEP::tesla));
    }
    if(maxField!=0.)throw std::runtime_error("FCAL field is nonzero");m_record["maximum_abs_magnetic_field_tesla"]=maxField;
    m_record["region_cuts"]=Json::array();for(auto* r:*G4RegionStore::GetInstance()){
      Json v=Json::array();if(auto* cuts=r->GetProductionCuts())for(int i=0;i<4;++i)v.push_back(cuts->GetProductionCut(i)/CLHEP::mm);
      m_record["region_cuts"].push_back({{"name",std::string(r->GetName())},{"mm",v}});
    }
    for(const std::string name:{"e-","e+","gamma","pi-","proton","neutron"}){
      auto* p=G4ParticleTable::GetParticleTable()->FindParticle(name);if(!p)throw std::runtime_error("Required FCAL physics particle missing");
      auto* list=p->GetProcessManager()->GetProcessList();Json names=Json::array();bool limiter=false;
      for(std::size_t i=0;i<list->size();++i){const std::string process=(*list)[i]->GetProcessName();names.push_back(process);limiter|=process=="StepLimiter";
        if(process=="Cerenkov"||process=="Scintillation")throw std::runtime_error("Optical production enabled in raw-energy benchmark");}
      m_record["processes"][name]=names;if(name!="gamma"&&name!="neutron"&&!limiter)throw std::runtime_error("Charged StepLimiter missing");
    }
    m_record["optical_production_processes"]=Json::array();
    auto* particleIterator=G4ParticleTable::GetParticleTable()->GetIterator();particleIterator->reset();unsigned long auditedParticles=0;
    while((*particleIterator)()){auto* p=particleIterator->value();++auditedParticles;if(!p->GetProcessManager())continue;
      auto* list=p->GetProcessManager()->GetProcessList();for(std::size_t i=0;i<list->size();++i){const std::string name=(*list)[i]->GetProcessName();
        if(name=="Cerenkov"||name=="Scintillation"){m_record["optical_production_processes"].push_back({{"particle",std::string(p->GetParticleName())},{"process",name}});throw std::runtime_error("Optical production registered in particle table");}}
    }
    m_record["particle_process_tables_audited"]=auditedParticles;
    m_record["neutron_tracking_policy"]={{"choice","Unmodified FTFP_BERT default processes; no added detector time window. nKiller, if present, is a physics-list tracking cutoff, not detector readout."},
      {"numeric_thresholds","Process headers expose no getters; runtime UI-current values retained when available, not independently interpreted as getters."}};
    auto* ui=G4UImanager::GetUIpointer();
    for(const std::string c:{"/physics_engine/neutron/timeLimit","/physics_engine/neutron/energyCut"}){
      auto* command=ui->GetTree()->FindPath(c.c_str());
      m_record["neutron_tracking_policy"][c]=command?Json(command->GetCurrentValue()):Json(nullptr);
    }
    m_record["absorber_materials"]=Json::array();for(auto* m:*G4Material::GetMaterialTable())if(std::string(m->GetName()).find("tungsten")!=std::string::npos)
      m_record["absorber_materials"].push_back({{"name",std::string(m->GetName())},{"density_g_cm3",m->GetDensity()/(CLHEP::g/CLHEP::cm3)},{"radiation_length_mm",m->GetRadlen()/CLHEP::mm},{"nuclear_interaction_length_mm",m->GetNuclearInterLength()/CLHEP::mm}});
    m_record["rng_engine"]=G4Random::getTheEngine()->name();m_record["begin_run_rng_seed"]=G4Random::getTheEngine()->getSeed();save();
  }
  void end(const G4Run* run)override{m_record["events"]=run->GetNumberOfEvent();m_record["status"]="complete";save();}
};
}
DECLARE_GEANT4ACTION(nODDFCALResponseAudit)

namespace {
struct EventState {int event=-1;long seed=0;double escaped=0.;unsigned long positive=0,callbacks=0;std::map<ID,double> steps;std::set<std::pair<int,int>> identities;};
thread_local EventState state;
}
namespace dd4hep::sim {
class nODDFCALStepObserver : public Geant4SteppingAction {
public:
  nODDFCALStepObserver(Geant4Context* c,const std::string& n):Geant4SteppingAction(c,n){}
  void operator()(const G4Step* step,G4SteppingManager*)override{
    const auto* pre=step->GetPreStepPoint();const auto* post=step->GetPostStepPoint();const auto* pv=pre->GetPhysicalVolume();
    if(post->GetStepStatus()==fWorldBoundary)state.escaped+=post->GetKineticEnergy();
    if(!pv||!pv->GetLogicalVolume()->GetSensitiveDetector())return;
    if(state.event<0||pv->GetLogicalVolume()->GetSensitiveDetector()->GetName()!="FCAL")throw std::runtime_error("Unexpected FCAL observer context");
    ++state.callbacks;const double raw=step->GetTotalEnergyDeposit();
    if(!std::isfinite(raw)||raw<0.||step->GetTrack()->GetWeight()!=1.)throw std::runtime_error("FCAL edep/weight invalid");
    if(step->GetTrack()->GetDefinition()==G4OpticalPhoton::OpticalPhotonDefinition())throw std::runtime_error("Unexpected optical photon");
    if(!(raw>0.))return;
    if(std::fegetround()!=FE_TONEAREST||!state.identities.emplace(step->GetTrack()->GetTrackID(),step->GetTrack()->GetCurrentStepNumber()).second)throw std::runtime_error("Duplicate step or rounding policy changed");
    const auto contribution=Geant4Calorimeter::Hit::extractContribution(step,true);
    if(contribution.deposit!=raw)throw std::runtime_error("Quenched or weighted quartz contribution");
    const auto* touch=pre->GetTouchable();const auto global=.5*(pre->GetPosition()+post->GetPosition());const auto local=touch->GetHistory()->GetTopTransform().TransformPoint(global);
    auto& mapping=Geant4Mapping::instance();const ID rawID=mapping.volumeManager().volumeID(touch);
    const auto segmentation=mapping.detectorDescription().readout("FCALHits").segmentation();
    const ID cell=segmentation.cellID(dd4hep::Position(local.x()/CLHEP::mm*dd4hep::mm,local.y()/CLHEP::mm*dd4hep::mm,local.z()/CLHEP::mm*dd4hep::mm),
      dd4hep::Position(global.x()/CLHEP::mm*dd4hep::mm,global.y()/CLHEP::mm*dd4hep::mm,global.z()/CLHEP::mm*dd4hep::mm),rawID);
    checkID(cell);if(!fcalCells.count(cell)||cell!=rawID)throw std::runtime_error("Positive quartz step failed physical fibre assignment");
    state.steps[cell]+=raw;++state.positive;
  }
};
class nODDFCALObserver : public Geant4EventAction {
  std::ofstream m_stream;
public:
  nODDFCALObserver(Geant4Context* c,const std::string& n):Geant4EventAction(c,n){}
  void begin(const G4Event* event)override{
    if(state.event>=0||event->IsAborted())throw std::runtime_error("FCAL event begin invalid");state=EventState{};state.event=event->GetEventID();state.seed=G4Random::getTheSeed();
    if(!m_stream.is_open()){
      const std::string path=std::string(std::getenv("NODD_FCAL_AUDIT"))+"/events-"+std::to_string(G4Threading::G4GetThreadId())+".jsonl";
      if(std::filesystem::exists(path))throw std::runtime_error("Refusing observer overwrite");m_stream.open(path);if(!m_stream)throw std::runtime_error("Cannot open FCAL event audit");
    }
  }
  void end(const G4Event* event)override{
    if(event->IsAborted()||state.event!=event->GetEventID())throw std::runtime_error("Incomplete FCAL event");
    auto* hce=event->GetHCofThisEvent();if(!hce)throw std::runtime_error("Missing FCAL native hit container");
    std::map<ID,double> native;bool present=false;Json pop=Json::array({0.,0.}),side=Json::array({0.,0.}),towers=Json::object();
    for(std::size_t i=0;i<hce->GetCapacity();++i){auto* hits=dynamic_cast<Geant4HitCollection*>(hce->GetHC(i));if(!hits)continue;
      if(hits->GetName()!="FCALHits")throw std::runtime_error("Foreign FCAL native collection");if(present)throw std::runtime_error("Duplicate native FCAL collection");present=true;
      for(std::size_t j=0;j<hits->GetSize();++j){const auto* hit=static_cast<const Geant4Calorimeter::Hit*>(hits->hit(j).data());const ID id=hit->cellID;checkID(id);
        if(!fcalCells.count(id)||!std::isfinite(hit->energyDeposit)||hit->energyDeposit<=0.||!native.emplace(id,hit->energyDeposit).second)throw std::runtime_error("Invalid/duplicate native FCAL cell");}
    }
    if(!present||native.size()!=state.steps.size())throw std::runtime_error("Independent quartz-step/native-cell keys differ");
    double stepSum=0.,nativeSum=0.,maximum=0.;Json cells=Json::array();
    for(const auto& entry:state.steps){const auto found=native.find(entry.first);if(found==native.end())throw std::runtime_error("Sensitive step missing native cell");
      const double difference=std::abs(entry.second-found->second);maximum=std::max(maximum,difference/CLHEP::GeV);
      if(difference>1e-8*CLHEP::GeV+1e-9*std::abs(found->second))throw std::runtime_error("Positive quartz step/native fibre energy closure failed");
      stepSum+=entry.second;nativeSum+=found->second;const auto& m=fcalCells.at(entry.first);
      pop[m.population]=pop[m.population].get<double>()+found->second/CLHEP::GeV;side[m.side-1]=side[m.side-1].get<double>()+found->second/CLHEP::GeV;
      const std::string tower="side"+std::to_string(m.side)+"/ring"+std::to_string((entry.first>>24)&3)+"/sector"+std::to_string((entry.first>>26)&15);
      if(!towers.contains(tower))towers[tower]=0.;towers[tower]=towers[tower].get<double>()+found->second/CLHEP::GeV;
      cells.push_back({entry.first,found->second/CLHEP::GeV});
    }
    const Json row={{"event",state.event},{"thread_id",G4Threading::G4GetThreadId()},{"begin_event_rng_seed",state.seed},{"end_event_rng_seed",G4Random::getTheSeed()},
      {"step_energy_GeV",stepSum/CLHEP::GeV},{"native_hit_energy_GeV",nativeSum/CLHEP::GeV},{"native_hit_count",native.size()},
      {"positive_sensitive_steps",state.positive},{"sensitive_callbacks",state.callbacks},{"maximum_step_native_cell_error_GeV",maximum},
      {"native_population_energies_GeV",pop},{"native_side_energies_GeV",side},{"native_tower_energies_GeV",towers},{"native_cells",cells},{"world_escape_kinetic_GeV",state.escaped/CLHEP::GeV}};
    m_stream<<row.dump()<<'\n';m_stream.flush();if(!m_stream)throw std::runtime_error("Cannot write FCAL observer event");state.event=-1;
  }
};
}
DECLARE_GEANT4ACTION(nODDFCALStepObserver)
DECLARE_GEANT4ACTION(nODDFCALObserver)

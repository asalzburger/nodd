// Additional all-material and world-exit scores, independent of readout filters.
#include <DDG4/Factories.h>
#include <DDG4/Geant4EventAction.h>
#include <DDG4/Geant4SteppingAction.h>
#include <DDG4/Geant4Mapping.h>
#include <G4Event.hh>
#include <G4Step.hh>
#include <G4SystemOfUnits.hh>
#include <G4Threading.hh>
#include <TGeoManager.h>
#include <nlohmann/json.hpp>
#include <array>
#include <cmath>
#include <cstdlib>
#include <fstream>
#include <mutex>
#include <stdexcept>
#include <unordered_map>
#include <vector>

namespace {
enum Owner { World, Pipe, Tracker, Signals, ECAL, HCAL, FCAL, Count };
using Owners = std::unordered_map<const TGeoVolume*,int>;
std::once_flag once;
std::vector<int> owners;

void visit(Owners& table, const TGeoVolume* v, int id) {
  if (!v) throw std::runtime_error("Missing volume");
  auto [it,fresh] = table.emplace(v,id);
  if (it->second!=id) throw std::runtime_error("Conflicting volume ownership");
  if (fresh) for (int i=0; i<v->GetNdaughters(); ++i)
    visit(table,v->GetNode(i)->GetVolume(),id);
}

void classify() {
  auto& map = dd4hep::sim::Geant4Mapping::instance();
  auto& d = map.detectorDescription();
  Owners table;
  table.emplace(d.worldVolume().ptr(),World);
  std::ifstream input(std::string(std::getenv("JOINT_AUDIT"))+"/systems.json");
  nlohmann::json systems;
  input >> systems;
  for (const auto& s : systems) {
    const int id=s.at("id");
    const auto name=s.at("name").get<std::string>();
    int group=-1;
    if (id>=1 && id<=7) group=Tracker;
    else if (id==10 || id==11) group=ECAL;
    else if (id==13 || id==14 || id==16) group=HCAL;
    else if (id==15) group=FCAL;
    else throw std::runtime_error("Unknown detector "+name);
    visit(table,d.detector(name).placement().volume().ptr(),group);
  }
  if (d.detectors().count("BeamPipe")) {
    visit(table,d.detector("BeamPipe").placement().volume().ptr(),Pipe);
    visit(table,d.manager().FindVolumeFast("BeamPipe_bore"),Pipe);
  }
  if (d.detectors().count("TrackerPanelFixture"))
    visit(table,d.detector("TrackerPanelFixture").placement().volume().ptr(),Signals);
  for (const auto& [v,lv] : map.data().g4Volumes) {
    if (!lv) continue;
    const size_t i=lv->GetInstanceID();
    if (i>=owners.size()) owners.resize(i+1,-1);
    if (owners[i]!=-1) throw std::runtime_error("Shared logical volume");
    owners[i]=table.at(v.ptr());
  }
}

struct Score {
  std::array<double,Count> energy{};
  double escape=0, neutrinos=0;
  int primary=0, steps=0;
};
thread_local Score score;
}

namespace dd4hep::sim {
class ShowerSteps : public Geant4SteppingAction {
public:
  ShowerSteps(Geant4Context* c,const std::string& n):Geant4SteppingAction(c,n){}
  void operator()(const G4Step* step,G4SteppingManager*) override {
    const auto* track=step->GetTrack();
    const auto* post=step->GetPostStepPoint();
    ++score.steps;
    if (track->GetParentID()==0 && track->GetCurrentStepNumber()==1) ++score.primary;
    if (post->GetStepStatus()==fWorldBoundary) {
      const int pdg=std::abs(track->GetDefinition()->GetPDGEncoding());
      auto& e=(pdg==12 || pdg==14 || pdg==16) ? score.neutrinos : score.escape;
      e+=post->GetKineticEnergy()/CLHEP::GeV;
    }
    const double deposit=step->GetTotalEnergyDeposit()/CLHEP::GeV;
    if (deposit==0) return;
    auto* lv=step->GetPreStepPoint()->GetPhysicalVolume()->GetLogicalVolume();
    score.energy.at(owners.at(lv->GetInstanceID()))+=deposit;
  }
};

class ShowerEvents : public Geant4EventAction {
  std::ofstream stream;
public:
  ShowerEvents(Geant4Context* c,const std::string& n):Geant4EventAction(c,n){}
  void begin(const G4Event*) override {
    std::call_once(once,classify);
    score={};
    if (!stream.is_open()) {
      auto path=std::string(std::getenv("JOINT_AUDIT"))+"/flow-";
      stream.open(path+std::to_string(G4Threading::G4GetThreadId())+".jsonl");
    }
  }
  void end(const G4Event* e) override {
    if (score.primary!=1 || score.steps<1) throw std::runtime_error("Bad primary count");
    stream << nlohmann::json{{"event",e->GetEventID()},{"energy",score.energy},
              {"escape",score.escape},{"neutrinos",score.neutrinos},{"steps",score.steps}}.dump()
           << std::endl;
    if (!stream) throw std::runtime_error("Shower write failed");
  }
};
}
DECLARE_GEANT4ACTION(ShowerSteps)
DECLARE_GEANT4ACTION(ShowerEvents)

// Diagnostic replay only. Re-evaluate DDG4's pre-touchable midpoint after
// sensitive processing. Never modify the hit, RNG, step, guard or geometry.
#include "Audit.cpp"
#include <DDG4/Geant4VolumeManager.h>
#include <DD4hep/Detector.h>
#include <G4TouchableHistory.hh>

namespace dd4hep::sim {
class nODDCombinedMidpoint : public nODDCombinedStepObserver {
  std::ofstream stream;
public:
  using nODDCombinedStepObserver::nODDCombinedStepObserver;
  void operator()(const G4Step* step, G4SteppingManager* manager) override {
    nODDCombinedStepObserver::operator()(step, manager);
    if (step->GetTotalEnergyDeposit() <= 0.) return;
    const auto* pre = step->GetPreStepPoint();
    const auto* logical = pre->GetPhysicalVolume()->GetLogicalVolume();
    const auto* sd = logical->GetSensitiveDetector();
    if (!sd || sd->GetName() != "LArEndcaps") return;
    if (!stream.is_open()) {
      stream.exceptions(std::ios::failbit | std::ios::badbit);
      stream.open(std::string(std::getenv("NODD_COMBINED_AUDIT")) + "/midpoint-" +
                  std::to_string(G4Threading::G4GetThreadId()) + ".jsonl");
      stream << "{\"active\":true}" << std::endl;
    }
    const auto* touch = pre->GetTouchable();
    const auto transform = touch->GetHistory()->GetTopTransform();
    const auto a = pre->GetPosition(), b = step->GetPostStepPoint()->GetPosition();
    const auto global = .5*(a+b), local = transform.TransformPoint(global);
    auto& mapping = Geant4Mapping::instance();
    const auto readout = mapping.detectorDescription().readout("LArEndcapHits");
    const auto raw = mapping.volumeManager().volumeID(touch);
    auto pos = [](const auto& v) {
      const auto p = v / CLHEP::mm * dd4hep::mm;
      return Position(p.x(), p.y(), p.z());
    };
    try {
      readout.segmentation().cellID(pos(local), pos(global), raw);
    } catch (const std::runtime_error& error) {
      auto xyz = [](const auto& p) {
        return std::array<double,3>{p.x()/CLHEP::mm, p.y()/CLHEP::mm, p.z()/CLHEP::mm};
      };
      const auto* t = step->GetTrack();
      const nlohmann::json record = {
        {"event",caloEvent.event}, {"track",t->GetTrackID()}, {"step",t->GetCurrentStepNumber()},
        {"pdg",t->GetDefinition()->GetPDGEncoding()}, {"raw_volume",raw}, {"volume",logical->GetName()},
        {"wheel",readout.idSpec().decoder()->get(raw,"wheel")}, {"reason",error.what()},
        {"edep_MeV",step->GetTotalEnergyDeposit()/CLHEP::MeV},
        {"pre_local_mm",xyz(transform.TransformPoint(a))}, {"post_local_mm",xyz(transform.TransformPoint(b))},
        {"mid_local_mm",xyz(local)}};
      stream << record.dump() << std::endl;
    }
  }
};
}
DECLARE_GEANT4ACTION(nODDCombinedMidpoint)

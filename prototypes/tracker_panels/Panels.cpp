// Standalone DES-043 passive signal fixture, following the combined forward
// prototype's native primitive and transform convention. No sensitive volumes.
#include <DD4hep/DetFactoryHelper.h>
#include <cmath>
#include <set>
#include <stdexcept>
#include <string>

namespace {
using namespace dd4hep;
using xml::Handle_t;

double value(Handle_t p, const char* key) {
  const double x = p.attr<double>(key);
  if (!std::isfinite(x)) throw std::runtime_error("Nonfinite panel input");
  return x;
}

Solid shape(Handle_t p) {
  const auto kind = p.attr<std::string>("kind");
  if (kind == "box")
    return Box(value(p,"sx")/2, value(p,"sy")/2, value(p,"length")/2);
  if (kind == "tube")
    return Tube(value(p,"inner"), value(p,"outer"), value(p,"length")/2,
                value(p,"start"), value(p,"end"));
  if (kind == "torus")
    return Torus(value(p,"major"), 0., value(p,"outer"), value(p,"start"), value(p,"delta"));
  throw std::runtime_error("Unsupported signal fixture shape " + kind);
}

Ref_t panels(Detector& detector, Handle_t h, SensitiveDetector) {
  const auto name = h.attr<std::string>("name");
  DetElement result(name, h.attr<int>("id"));
  Assembly body(name);
  std::set<std::string> names;
  for (xml::Collection_t p(h, "piece"); p; ++p) {
    const auto key = p.attr<std::string>("name");
    if (!names.insert(key).second) throw std::runtime_error("Repeated panel part " + key);
    Volume volume(key, shape(p), detector.material(p.attr<std::string>("material")));
    Rotation3D rot(value(p,"a00"),value(p,"a01"),value(p,"a02"),
                   value(p,"a10"),value(p,"a11"),value(p,"a12"),
                   value(p,"a20"),value(p,"a21"),value(p,"a22"));
    Position origin(value(p,"x"),value(p,"y"),value(p,"z"));
    body.placeVolume(volume, Transform3D(rot, origin));
  }
  result.setPlacement(detector.pickMotherVolume(result).placeVolume(body));
  return result;
}
}
DECLARE_DETELEMENT(nODDTrackerPanels, panels)

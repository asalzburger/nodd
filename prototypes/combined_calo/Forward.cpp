// ADR-012 isolated PROTOTYPE. Adapted from prototypes/fcal_response/FCAL.cpp.
// One signed pair of end assemblies. A forward end contains the common core,
// optional collar and the relevant passive cooling extensions.
#include <DD4hep/DetFactoryHelper.h>
#include <cmath>
#include <functional>
#include <map>
#include <set>
#include <stdexcept>
#include <string>

namespace {
using namespace dd4hep;
using xml::Handle_t;

double value(Handle_t h, const char* name) {
  const double x = h.attr<double>(name);
  if (!std::isfinite(x)) throw std::runtime_error("FCAL nonfinite dimension");
  return x;
}

Transform3D pose(Handle_t h) {
  return Transform3D(Rotation3D(value(h,"a00"),value(h,"a01"),value(h,"a02"),
      value(h,"a10"),value(h,"a11"),value(h,"a12"),
      value(h,"a20"),value(h,"a21"),value(h,"a22")),
      Position(value(h,"x"),value(h,"y"),value(h,"z")));
}

Solid shape(Handle_t h) {
  const auto kind = h.attr<std::string>("kind");
  if (kind == "box") return Box(value(h,"sx")/2,value(h,"sy")/2,value(h,"sz")/2);
  if (kind == "tube" || kind == "tube_segment")
    return Tube(value(h,"rmin"),value(h,"rmax"),value(h,"length")/2,
                value(h,"start_deg"),value(h,"end_deg"));
  if (kind == "torus")
    return Torus(value(h,"major"), value(h,"rmin"), value(h,"rmax"),
                 value(h,"start_deg"), value(h,"delta_deg"));
  throw std::runtime_error("FCAL unsupported native primitive " + kind);
}

Ref_t createFCAL(Detector& detector, Handle_t h, SensitiveDetector sd) {
  const auto name = h.attr<std::string>("name");
  const int system = h.attr<int>("id");
  if (system != 15) throw std::runtime_error("Combined forward system must be 15");
  DetElement result(name, system);
  sd.setType("calorimeter");
  std::map<std::string,Handle_t> nodes;
  std::map<std::string,Volume> volumes;
  std::set<std::string> active;
  for (xml::Collection_t v(h,"volume"); v; ++v) {
    const auto key = v.attr<std::string>("name");
    if (!nodes.emplace(key,v).second) throw std::runtime_error("FCAL duplicate logical volume");
  }
  std::function<Volume(const std::string&)> build = [&](const std::string& key) -> Volume {
    if (volumes.count(key)) return volumes.at(key);
    if (!nodes.count(key) || !active.insert(key).second) throw std::runtime_error("FCAL missing/cyclic volume " + key);
    auto node = nodes.at(key);
    auto q = node.child(_Unicode(shape));
    const auto kind = q.attr<std::string>("kind");
    Volume volume;
    if (kind == "assembly") volume = Assembly(key);
    else volume = Volume(key,shape(q),detector.material(node.attr<std::string>("material")));
    if (node.attr<std::string>("role") == "silica_core") volume.setSensitiveDetector(sd);
    for (xml::Collection_t p(node,"place"); p; ++p) {
      auto placed = volume.placeVolume(build(p.attr<std::string>("ref")),p.attr<int>("number"),pose(p));
      for (const auto* field : {"component","fibre","population","ring","sector"})
        if (p.hasAttr(field)) placed.addPhysVolID(field,p.attr<int>(field));
    }
    active.erase(key);
    volumes.emplace(key,volume);
    return volume;
  };
  const auto body = build(h.attr<std::string>("body"));
  Assembly full(name);
  std::set<int> sides;
  for (xml::Collection_t p(h,"side"); p; ++p) {
    const int side = p.attr<int>("side");
    if ((side != 1 && side != 2) || !sides.insert(side).second) throw std::runtime_error("FCAL invalid signed side");
    auto placed = full.placeVolume(body,side,pose(p));
    placed.addPhysVolID("side",side);
  }
  if (sides.size() != 2) throw std::runtime_error("FCAL requires both source ends");
  auto world = detector.pickMotherVolume(result);
  auto placed = world.placeVolume(full);
  placed.addPhysVolID("system",system);
  result.setPlacement(placed);
  return result;
}
}
DECLARE_DETELEMENT(nODDCombinedForward, createFCAL)

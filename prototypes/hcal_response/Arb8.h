#pragma once

#include <cmath>
#include <stdexcept>
#include <utility>
#include <vector>

namespace nodd::hcal {

// The compact stores two corresponding XY loops, at -z then +z. ROOT
// requires both clockwise as seen from +z. Keep vertex 0 on each face
// fixed and apply the same permutation to preserve all four side edges.
inline void clockwiseArb8(std::vector<double>& xy) {
  if (xy.size() != 16)
    throw std::runtime_error("HCAL arb8 requires eight vertices");

  const auto orientation = [&](int start) {
    // HCAL trapezoids have two strictly convex quadrilateral faces.
    // Check every turn, including the closing edges, before reordering.
    bool ccw = false;
    for (int i = 0; i < 4; ++i) {
      const int a = start + 2 * i;
      const int b = start + 2 * ((i + 1) % 4);
      const int c = start + 2 * ((i + 2) % 4);
      const double cross = (xy[b] - xy[a]) * (xy[c+1] - xy[b+1])
                         - (xy[b+1] - xy[a+1]) * (xy[c] - xy[b]);
      if (!std::isfinite(cross) || cross == 0 || (i && (cross > 0) != ccw))
        throw std::runtime_error("HCAL arb8 requires a strictly convex face");
      ccw = cross > 0;
    }
    return ccw;
  };
  const bool ccw = orientation(0);
  if (orientation(8) != ccw)
    throw std::runtime_error("HCAL arb8 faces have opposite winding");
  if (ccw) {
    for (int start : {0, 8}) {
      std::swap(xy[start+2], xy[start+6]);
      std::swap(xy[start+3], xy[start+7]);
    }
  }
}

}  // namespace nodd::hcal

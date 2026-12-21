// Pure C++ regression for the HCAL compact to ROOT vertex convention.
#include "Arb8.h"
#include <limits>

using nodd::hcal::clockwiseArb8;
using Vertices = std::vector<double>;

void reject(Vertices xy) {
  try {
    clockwiseArb8(xy);
  } catch (const std::runtime_error&) {
    return;
  }
  throw std::logic_error("accepted malformed HCAL faces");
}

int main() {
  // Distinct tapered, off-centre faces expose any side-edge permutation.
  const Vertices raw{-2,-1, 2,-1, 2,1, -2,1,   -3,-2, 5,-2, 5,2, -3,2};
  const Vertices expected{-2,-1, -2,1, 2,1, 2,-1,   -3,-2, -3,2, 5,2, 5,-2};
  auto xy = raw;
  clockwiseArb8(xy);
  if (xy != expected) throw std::logic_error("changed corner correspondence");
  clockwiseArb8(xy);
  if (xy != expected) throw std::logic_error("changed clockwise input");

  // Mirrored rail with a different starting corner.
  xy = {-2,1, -4,1, -4,-1, -2,-1,   -3,1, -5,1, -5,-1, -3,-1};
  clockwiseArb8(xy);
  if (xy != Vertices{-2,1, -2,-1, -4,-1, -4,1,   -3,1, -3,-1, -5,-1, -5,1})
    throw std::logic_error("mirrored rail");

  reject({});
  xy = raw;
  xy.pop_back();
  reject(xy);
  xy = raw;
  std::swap(xy[2], xy[6]);
  std::swap(xy[3], xy[7]);
  reject(xy);  // opposite senses
  xy = raw;
  xy[10] = xy[8];
  reject(xy);  // repeated corner
  xy = raw;
  std::swap(xy[0], xy[2]);
  reject(xy);  // crossed face
  xy = raw;
  xy[15] = std::numeric_limits<double>::infinity();
  reject(xy);
}

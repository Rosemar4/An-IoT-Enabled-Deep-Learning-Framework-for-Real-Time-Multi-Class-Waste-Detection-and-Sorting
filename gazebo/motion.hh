#pragma once
#include <algorithm>
#include <cmath>

namespace sortify {
inline double angle(int route, int motor, double seconds) {
  if (route % 2 != motor) return 0;
  const auto ramp = [](double t) {
    t = std::clamp(t, 0., 1.);
    return t*t*(3-2*t);
  };
  return (route < 2 ? .72 : -.72) *
      (ramp(seconds/.75) - ramp((seconds-1.65)/.75));
}
inline int bin(double x, double y, double z) {
  if (z < .005 || z > .19 || std::abs(x) < .006 ||
      std::abs(y) < .006 || std::abs(x) > .313 || std::abs(y) > .263)
    return -1;
  return y > 0 ? (x > 0 ? 0 : 1) : (x < 0 ? 2 : 3);
}
}

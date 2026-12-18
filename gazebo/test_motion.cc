#include "motion.hh"
#include <cassert>
#include <iostream>
int main() {
  for (int r=0;r<4;++r) {
    double q=0;
    // Independent sliding approximation, ignoring rotation of the load.
    double distance=0, speed=0;
    for (int k=0;k<=3000;k++) {
      const double t=k*.001;
      assert(sortify::angle(r,1-r%2,t)==0);
      const double target=sortify::angle(r,r%2,t);
      assert(std::abs(target)<=.721);
      q+=.001*std::clamp(45*(target-q),-1.65,1.65);
      if(distance<.172) {
        speed+=.001*9.81*std::max(0.,sin(std::abs(q))-.22*cos(q));
        distance+=.001*speed;
      }
      if(k==1200) {
        double a=(.172*cos(q)+.032*sin(std::abs(q)))/sqrt(2.);
        double x=std::copysign(a,q)*(r%2 ? -1:1);
        assert(distance>=.172);
        assert(sortify::bin(x,std::copysign(a,q),.07)==r);
      }
    }
    assert(std::abs(q)<.0001);
  }
  assert(sortify::bin(0,0,.43)==-1);
  assert(sortify::bin(NAN,.1,.1)==-1);
  for (int item=0; item<4; ++item)
    for (int command=0; command<4; ++command)
      for (int actual=-1; actual<4; ++actual) {
        const auto result=sortify::landing(item,command,actual);
        assert(result.followed==(actual==command));
        assert(result.sorted==(actual==item));
      }
  std::cout<<"4 trajectories and neutral return passed (analytical only)\n";
}

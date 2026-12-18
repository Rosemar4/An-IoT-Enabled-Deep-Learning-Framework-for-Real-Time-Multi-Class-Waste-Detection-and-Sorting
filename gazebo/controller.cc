#include <gazebo/gazebo.hh>
#include <gazebo/physics/physics.hh>
#include <gazebo/transport/transport.hh>
#include <gazebo/msgs/msgs.hh>
#include <atomic>
#include <cstdio>
#include <fstream>
#include <functional>
#include "motion.hh"

namespace gazebo {
class Sortify : public WorldPlugin {
  physics::WorldPtr world;
  physics::JointPtr servo[2];
  physics::ModelPtr load[4];
  const char *names[4] = {"bottle","can","nylon","organic"};
  std::string dir;
  bool requested = false, vision = false, check = false, done = false;
  int cycle = 0, item = 0, route = -1, passed = 0;
  double next = 0, start = 0, release = -1;
  std::atomic<int> request{-1};
  transport::NodePtr node;
  transport::SubscriberPtr sub;
  event::ConnectionPtr update;

  void frame(ConstImageStampedPtr &msg) {
    const int id = request.exchange(-1);
    if (id < 0) return;
    const auto &im = msg->image();
    if (im.data().size() != im.width()*im.height()*3) return;
    const std::string path = dir + "/" + std::to_string(id) + ".ppm";
    std::ofstream out(path+".tmp", std::ios::binary);
    out << "P6\n" << im.width() << " " << im.height() << "\n255\n";
    out.write(im.data().data(), im.data().size());
    out.close();
    std::rename((path+".tmp").c_str(), path.c_str());
  }

  void place(bool active) {
    auto m = load[item];
    auto link = m->GetLink("body");
    link->SetGravityMode(active);
    link->SetLinearVel(ignition::math::Vector3d::Zero);
    link->SetAngularVel(ignition::math::Vector3d::Zero);
    m->SetWorldPose(ignition::math::Pose3d(active ? 0. : 2.+item, 0.,
                                          active ? .48 : 0.,0.,0.,0.));
    link->SetEnabled(true);
  }

  void step() {
    if (done) return;
    double now = world->SimTime().Double();
    for (int i=0; i<2; ++i) {
      double target = release < 0 ? 0 : sortify::angle(route,i,now-release);
      double speed = std::clamp(45*(target-servo[i]->Position(0)), -1.65, 1.65);
      servo[i]->SetParam("fmax",0,0.18);
      servo[i]->SetParam("vel",0,speed);
    }
    if (now < next) return;
    if (start < 0) {
      requested = false;
      item = cycle%4;
      place(true);
      start = now;
      next = now + .85;
      std::cout << "SORTIFY | tray: " << names[item] << std::endl;
      if (vision) next = now + .5;
      return;
    }
    if (release < 0) {
      if (vision && !requested) {
        requested=true;
        request.store(cycle);
        next = now + .1;
        return;
      }
      route = item;
      if (vision) {
        const auto path = dir+"/"+std::to_string(cycle)+".txt";
        int prediction;
        if (std::ifstream(path) >> prediction) {
          std::remove(path.c_str());
          if (prediction>=0 && prediction<4) route = prediction;
          else if (std::getenv("STRICT")) {
            std::cout << "Unrecognised | removing sample without tipping" << std::endl;
            place(false); ++cycle; start=-1; next=now+.6; return;
          } else std::cout << "No supported detection | scripted fallback" << std::endl;
        } else if (now-start < 15) {
          next=now+.1; return;
        } else {
          request.store(-1);
          std::cout << "Camera timeout | check rendering and detector" << std::endl;
          if (!std::getenv("STRICT")) std::cout << "Using scripted fallback" << std::endl;
          if (std::getenv("STRICT")) {
            place(false); ++cycle; start=-1; next=now+.6; return;
          }
        }
      }
      release=now;
      next=now+3;
      std::cout << "Servo " << route%2+1 << " -> bin " << route+1 << std::endl;
      return;
    }
    auto p=load[item]->WorldPose().Pos();
    int actual=sortify::bin(p.X(),p.Y(),p.Z());
    const auto outcome = sortify::landing(item, route, actual);
    if (outcome.sorted) ++passed;
    std::cout << "Landed in bin " << actual+1 << " at " << p
              << " | commanded bin " << route+1 << (outcome.followed ? " reached" : " missed")
              << " | expected bin " << item+1 << (outcome.sorted ? " PASS" : " MISS") << std::endl;
    ++cycle;
    if (check && cycle==4) {
      done=true;
      std::ofstream(dir+"/result") << passed << std::endl;
      return;
    }
    start=release=-1;
    next=now+.75;
  }

 public:
  void Load(physics::WorldPtr w, sdf::ElementPtr) override {
    world=w;
    if (auto run=std::getenv("SORTIFY_RUN")) dir=run;
    vision=std::getenv("SORTIFY_CAMERA") != nullptr;
    check=std::getenv("SORTIFY_CHECK") != nullptr;
    auto rig=w->ModelByName("sortify");
    for (int i=0;i<2;++i) servo[i]=rig->GetJoint("servo"+std::to_string(i+1));
    for (int i=0;i<4;++i) load[i]=w->ModelByName(names[i]);
    if (vision) {
      node.reset(new transport::Node());
      node->Init(w->Name());
      sub=node->Subscribe("~/sortify/base/eye/image",&Sortify::frame,this);
    }
    start=-1;
    next=check ? .2 : 3;
    update=event::Events::ConnectWorldUpdateBegin(std::bind(&Sortify::step,this));
  }
};
GZ_REGISTER_WORLD_PLUGIN(Sortify)
}

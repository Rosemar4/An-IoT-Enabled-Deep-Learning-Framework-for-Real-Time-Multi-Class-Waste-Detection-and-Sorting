

https://github.com/user-attachments/assets/9216534f-0afb-4a69-a102-2c685d7ef1f3


# SORTIFY in Gazebo Classic

This model approximates the photographed prototype. A 344 mm plywood disc sits above a translucent 640 × 540 mm tub. The cross dividers meet under a two-axis servo mount. Dimensions, pivot offsets, bin order, torque and friction are estimates. The model skips the Arduino radio link and drives the two ODE joint motors directly.

## Launch on Ubuntu 22.04 or WSL2 with WSLg

From a new terminal with Git installed, run once:

```bash
git clone --depth 1 -b main https://github.com/Rosemar4/An-IoT-Enabled-Deep-Learning-Framework-for-Real-Time-Multi-Class-Waste-Detection-and-Sorting.git SORTIFY-sim && cd SORTIFY-sim && bash gazebo/run.sh --yolo
```

The launcher installs missing Gazebo Classic 11 development packages via sudo, builds with one compiler job and creates an isolated Python environment for CPU inference. Allow internet access and disk space for the first run. The model alone is 12.8 MB. System packages can be much larger. No ROS workspace or real webcam is required. Close Gazebo to stop. Run subsequent commands from the cloned repository root.

| Command | Behaviour |
| --- | --- |
| `bash gazebo/run.sh` | Offline mechanical demo after system setup. Cycles all four known labels without YOLO. |
| `bash gazebo/run.sh --yolo` | Run YOLOv8n on the simulated camera. An unsupported or weak detection or camera timeout uses a logged scripted route. A supported wrong prediction can misroute an item. |
| `bash gazebo/run.sh --strict` | Only a supported prediction can trigger the servos. Remove unrecognised samples without tipping. |
| `bash gazebo/run.sh --check` | Headless four-drop Gazebo test. Exit successfully only if all four measured item centres are in the target bins after three simulated seconds each. |

The terminal reports whether the object reached the commanded bin. PASS means it landed in the bin for its actual class. A scripted fallback can pass this landing check without a successful detection.

Each item is placed above the tray. Gazebo handles contact, sliding and falling. Reusing a sample removes it from its previous bin. The terminal prints the selected servo and measured bin. Bin 0 means outside the accepted landing region. The payload collision shapes approximate rigid bodies, including the folded nylon. This is a mechanism demonstration, unsuitable for estimating real-world sorting accuracy or servo loads.

| Bin | Colour | Sample | Servo | Direction in world coordinates |
| --- | --- | --- | --- | --- |
| 1 | Blue | Bottle | 1 | +X +Y |
| 2 | Coral | Can | 2 | −X +Y |
| 3 | Violet | Nylon | 1 | −X −Y |
| 4 | Green | Organic | 2 | +X −Y |

## Detection

The [YOLOv8n ONNX export](https://huggingface.co/webml/yolov8n/blob/main/onnx/yolov8n.onnx) is checksum-verified before being cached. Inference is local. The [COCO labels](https://docs.ultralytics.com/datasets/detect/coco/) used here are bottle (39) and food (46–55) as a proxy for organic. There are no dedicated can or nylon classes. The simple rendered shapes may all be missed. The highest-scoring centred prediction must reach 0.30 confidence. A fallback is never a detector success.

For a trained SORTIFY YOLOv8 **detection** model exported to ONNX at 640 × 640 without NMS, set the labels in the exact class index order used during training. Example:

```bash
SORTIFY_MODEL="$HOME/best.onnx" SORTIFY_LABELS=bottle,can,nylon,organic bash gazebo/run.sh --strict
```

If WSLg opens a black window try `LIBGL_ALWAYS_SOFTWARE=1 bash gazebo/run.sh`. If memory is tight start with the mechanical demo. Edit dimensions and colours in `gazebo/world.py`, timing in `gazebo/motion.hh`, and routing in `gazebo/vision.py`.

## Checks without Gazebo

```bash
python3 gazebo/test_world.py
g++ -std=c++17 gazebo/test_motion.cc -o /tmp/sortify-motion && /tmp/sortify-motion
python3 gazebo/test_vision.py  # needs NumPy and Pillow
```

These check XML and geometry, a simplified sliding calculation, and synthetic detector outputs. They do not exercise Gazebo or real weights. Use the headless command above for physics verification.

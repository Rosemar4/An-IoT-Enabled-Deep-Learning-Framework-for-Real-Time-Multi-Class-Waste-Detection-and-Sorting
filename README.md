# An IoT-Enabled Deep Learning Framework for Real-Time Multi-Class Waste Detection and Automated Sorting

**SORTIFY** · [Paper and citation](paper/) · [Dataset](dataset/) · [Gazebo](gazebo/)

I built SORTIFY to separate bottles, cans, nylon and organic waste. A camera captures each item, YOLOv8n identifies it, and an Arduino controls two servos that tilt the circular tray towards the right compartment.

[Python code](python%20sortify_main.py) · [Arduino sketch](C%2B%2B%20sortify_main.ino) · [Training results](train_results_new/kaggle/working/runs/detect/train/)

## Watch SORTIFY in action

https://github.com/user-attachments/assets/4ef2fa3c-43f9-4b3f-b41e-8dd67b9d91b7

## Try the four-bin demo

On Ubuntu 22.04 with a desktop display, run the following from a new terminal. The launcher installs missing Gazebo dependencies on first use. This demo uses preset labels and skips the YOLO download.

```bash
git clone --depth 1 https://github.com/Rosemar4/An-IoT-Enabled-Deep-Learning-Framework-for-Real-Time-Multi-Class-Waste-Detection-and-Sorting.git SORTIFY-sim
cd SORTIFY-sim && bash gazebo/run.sh
```

Already cloned the project? Run `bash gazebo/run.sh` from the repository root. For a headless check, use `bash gazebo/run.sh --check`.

[Camera mode and setup](gazebo/README.md) · [Original three-class dataset](https://drive.google.com/drive/folders/1KAMCklkbJRYuBIlKmLi7ELV77DJ30og-?usp=sharing)

## YOLOv8n validation results

I trained YOLOv8n for 100 epochs at 640 × 640. These scores measure waste detection on the validation set. Physical sorting success is a separate measurement.

| Epoch | mAP@50 | mAP@50–95 | Precision | Recall |
| --- | ---: | ---: | ---: | ---: |
| 81 | **90.13%** | 77.47% | 93.34% | 82.85% |
| 84 | 89.91% | **78.40%** | 91.71% | 86.23% |
| 100 (final) | 88.79% | 78.32% | 91.58% | 84.20% |

Bold values mark the highest score for each mAP metric across all 100 epochs. Run `python3 tools/check_results.py` from the repository root to verify both peak rows and the final epoch against the training log.

[Training log](train_results_new/kaggle/working/runs/detect/train/results.csv) · [Training curves](train_results_new/kaggle/working/runs/detect/train/results.png) · [Precision–recall curve](train_results_new/kaggle/working/runs/detect/train/BoxPR_curve.png) · [Confusion matrix](train_results_new/kaggle/working/runs/detect/train/confusion_matrix_normalized.png)

## Gazebo simulation

I recreated the same tray and four compartments in Gazebo. One servo tips the tray towards bins 1 and 3. The other handles bins 2 and 4. Gravity carries the item into the bin, then the tray returns to level.

## Live demo

<img width="1414" height="2000" alt="SORTIFY project demonstration" src="https://github.com/user-attachments/assets/93b979e2-e1e7-40c4-8eee-95609d058b42" />

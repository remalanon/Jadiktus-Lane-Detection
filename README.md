# Team Jadiktus: Lane and Road-Mark Detection

Computer Vision course project, **Camarines Sur Polytechnic Colleges, College of Computer Studies**  
Instructor: GULANE, Elena Clarexe  
GitHub: https://github.com/remalanon/Jadiktus-Lane-Detection

## Group members (BS Computer Science – A)
- MALANON, Remar
- ATIENZA, Lawrence
- ORTINERO, Frederick
- RAÑA, Mark Vincent
- PARRO, Carl Gerald
- MORANDARTE, John Careal

## Assigned specialization
**Specialization 7: Lane and Road-Mark Detection.** The Final robot must SEE the lane or painted line, DECIDE the steering correction and road pattern, and ACT through autonomous motor control.

**Status: Final (SEE → DECIDE → ACT).** The live demonstration used `models/best.onnx`.

## Project description
The demonstrated model is a 5-class YOLOv8n-seg network. It segments divider-line, dotted-line, double-line, road-sign-line, and solid-line. The Control Station turns those masks into a steering error, a straight / left-curve / right-curve estimate, and differential wheel commands. An ESP32 drives the 4WD chassis from UDP packets.

The training folder also contains `lane` and `line` labels from low-angle motorcycle frames. The demonstrated ONNX file does not output those two classes.

## System overview
```
Phone IP camera / webcam
  -> latest-frame grabber
  -> rotate + ROI crop
  -> YOLOv8n-seg (models/best.onnx, 640, conf 0.35)
  -> masks + class + confidence
  -> lane or line target, steering error, road pattern
  -> PID differential mix
  -> UDP D,left,right at 20 Hz
  -> ESP32 + L298N + 4WD motors
```

## Hardware
| Component | Specification | Role |
|---|---|---|
| Chassis | 4WD differential platform | ACT |
| Motors | 4× TT DC gear motors | ACT |
| Driver | L298N / HW-095 | ACT |
| Controller | ESP32, UDP 4210 | ACT and 400 ms failsafe |
| Camera | Android phone IP Webcam, 2.4 GHz only | SEE |
| Access point | COMFAST CF-E314N | shared 2.4 GHz network |
| Host | Team laptop | SEE and DECIDE |
| Training GPU | NVIDIA RTX A5000 | offline training |

Vision is offloaded to the laptop. The ESP32 and the Android phone camera support 2.4 GHz only, so the robot cannot use 5 GHz. Even with the COMFAST CF-E314N access point, the 2.4 GHz link can lag or drop depending on the environment.

## Wiring diagram
![Team Jadiktus 4WD robot wiring diagram](demonstration/wiring_diagram_team.png)

The actual robot uses this team diagram. The blue ENB wire from the L298N goes to G23 of the ESP32 DevKit. ENA goes to G27, IN1/IN2 to G26/G25, IN3/IN4 to G14/G13, L298N 5V to ESP32 V5, and the 2× 18650 pack feeds L298N 12V through the power switch. Pin details: [`src/robot/README.md`](src/robot/README.md).

## Demonstration video
The autonomous lane-tracking run plays here on the GitHub page. This is the SEE → DECIDE → ACT demo. Figure-8 and extra course clips can be added later if the group sends more videos.

![Autonomous lane tracking demo](demonstration/autonomous_lane_tracking_demo.gif)

The MP4 file is also in the repository: [`autonomous_lane_tracking_demo.mp4`](demonstration/autonomous_lane_tracking_demo.mp4). GitHub downloads that file instead of playing it inside the README.

## Robot photographs
Front, side, camera mount, electronics, and extra views of the completed 4WD robot.

**Front**

![Front of the Jadiktus 4WD robot](demonstration/pictures/robot_front.jpg)

**Side**

![Side view of the chassis, motors, and electronics](demonstration/pictures/robot_side.jpg)

**Camera mount**

![Phone holder and camera mount](demonstration/pictures/camera_mount.jpg)

**Electronics**

![ESP32 DevKit, L298N, wiring, and 2× 18650 pack](demonstration/pictures/electronics.jpg)

**Rear**

![Rear view of the battery pack and phone mount](demonstration/pictures/robot_rear.jpg)

**Opposite side**

![Opposite side view](demonstration/pictures/robot_side_2.jpg)

**Electronics, second view**

![Second electronics view](demonstration/pictures/electronics_2.jpg)

**Extra side views**

![Extra side view](demonstration/pictures/robot_side_3.jpg)

![Extra three-quarter view](demonstration/pictures/robot_side_4.jpg)

![Extra side view with the power switch](demonstration/pictures/robot_side_5.jpg)

## Software
Python, Ultralytics YOLOv8, PyTorch, ONNX Runtime, OpenCV, NumPy, Pillow, Tkinter, Arduino IDE / ESP32 Core 3.x. See `requirements.txt`.

## Computer Vision methodology
Instance segmentation is used because lane marks are thin and diagonal. Lane mode centers between left and right markings, with a half-width fallback if one side is missing. Line mode tracks a painted stripe for the Figure-8 test. Details are in the Final report.

## Dataset
1,102 training / 153 validation / 112 testing images. Sources and counts: [`dataset/README.md`](dataset/README.md). Validation and testing contain the five required classes. Training also contains `lane` and `line` labels.

## Model
Demo weights: [`models/best.onnx`](models/best.onnx), 5 classes, 640×640. The paired checkpoint is [`models/best.pt`](models/best.pt). Loading instructions: [`models/README.md`](models/README.md).

## Installation
```bash
git clone https://github.com/remalanon/Jadiktus-Lane-Detection.git
cd Jadiktus-Lane-Detection
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate
pip install -r requirements.txt
```

## Running the system
```bash
# Final robot Control Station (loads models/best.onnx)
python robot_host.py

# Offline CV demo on a folder of images
python src/vision/demo_yolo.py --source lane_yolo/images/test --model models/best.onnx --out_dir results/unseen --no_display

# Re-evaluate the demonstrated model
python src/testing/evaluate_model.py --model models/best.onnx

# Decision-logic tests
python src/testing/test_decision.py

# 50-image unseen run
python src/testing/run_unseen.py --model models/best.onnx --limit 50
```

ESP32 setup is in [`src/robot/README.md`](src/robot/README.md). Copy `esp32_robot/wifi_secrets.h.example` to `wifi_secrets.h` before flashing.

## Sample results
Held-out test split, 112 images, Ultralytics 8.4.252 validation of `models/best.onnx`:

| Class | Mask P | Mask R | Mask mAP50 | Box mAP50 |
|---|---|---|---|---|
| divider-line | 0.757 | 0.720 | 0.753 | 0.824 |
| dotted-line | 0.823 | 0.647 | 0.763 | 0.901 |
| double-line (4 test instances) | 0.348 | 0.500 | 0.367 | 0.510 |
| road-sign-line | 0.712 | 0.625 | 0.593 | 0.606 |
| solid-line | 0.894 | 0.729 | 0.855 | 0.849 |
| **all classes** | **0.707** | **0.644** | **0.666** | **0.738** |

Mask mAP50-95 on the test split: 0.414. Validation mask mAP50: 0.755.

**Normalized confusion matrix**

![Normalized confusion matrix of models/best.onnx](report/figures/confusion_matrix_normalized.png)

**Confusion matrix**

![Confusion matrix of models/best.onnx](report/figures/confusion_matrix.png)

**Mask F1-confidence curve**

![Mask F1-confidence curve of models/best.onnx](report/figures/MaskF1_curve.png)

**Mask precision-recall curve**

![Mask precision-recall curve of models/best.onnx](report/figures/MaskPR_curve.png)

**Held-out validation predictions**

![Predictions of the Final model on a held-out validation batch](results/final/val_batch0_pred.jpg)

On 50 unseen held-out images, the demo ONNX model produced detections on 50/50 frames. The Control Station lost the lane on 1 of those frames. Full table: [`results/unseen/unseen_results.csv`](results/unseen/unseen_results.csv).

**Unseen: straight**

![Held-out frame with a near-zero error and a STRAIGHT pattern](results/unseen/2023-06-15_14-09-52-front_mp4_1680_jpg.rf.9373736b5c2522076d7c37daa70e9c7a_annotated.jpg)

**Unseen: steer right**

![Held-out frame with a rightward steering decision](results/unseen/2023-06-15_14-06-50-front_mp4_1980_jpg.rf.93ad38e16b225638bf05cc1bce309a8d_annotated.jpg)

**Unseen: lane lost**

![Held-out failure frame where the near marking is blocked](results/unseen/2023-06-15_14-41-02-front_mp4_1500_jpg.rf.213c57d1db7b6247f1fdf93c3243bc6d_annotated.jpg)

The other annotated frames are in [`results/unseen/`](results/unseen/).

## Required materials
| Material | Location |
|---|---|
| Source code | `src/`, `robot_host.py`, `esp32_robot/` |
| Dataset | [`dataset/README.md`](dataset/README.md), `lane_yolo/` |
| Trained model | [`models/`](models/) |
| Results | [`results/`](results/), confusion matrix and curves above |
| Robot photographs | [`demonstration/pictures/`](demonstration/pictures/) |
| Wiring diagram | [`demonstration/wiring_diagram_team.png`](demonstration/wiring_diagram_team.png) |
| Demonstration video | [`demonstration/autonomous_lane_tracking_demo.mp4`](demonstration/autonomous_lane_tracking_demo.mp4) |
| Final report | [`report/Jadiktus_Final_Project_Report.pdf`](report/Jadiktus_Final_Project_Report.pdf) |

## Repository structure
```
Jadiktus-Lane-Detection/
├── README.md
├── requirements.txt
├── robot_host.py
├── robot_settings.json
├── src/
│   ├── vision/demo_yolo.py
│   ├── training/Jadiktus_lane_colab_v2.ipynb
│   ├── testing/evaluate_model.py, run_unseen.py, test_decision.py
│   └── robot/
├── dataset/README.md
├── lane_yolo/
├── models/
├── results/
├── demonstration/
│   ├── pictures/
│   ├── autonomous_lane_tracking_demo.gif
│   └── autonomous_lane_tracking_demo.mp4
├── report/
│   └── Jadiktus_Final_Project_Report.pdf
└── esp32_robot/
```

Keep these GitHub files: README, source code, firmware without `wifi_secrets.h`, `models/best.onnx`, `models/best.pt`, `dataset/README.md`, `lane_yolo/`, selected results, robot photographs, the wiring diagram, the autonomous demo video, and `report/Jadiktus_Final_Project_Report.pdf`. Leave out `jadiktus_lane/`, `yolov8n-seg.pt`, `__pycache__/`, and local Wi-Fi secrets.

## Acknowledgments
- JPJ dataset, bestgetsbetter, CC BY 4.0
- DataCluster Labs road-line dataset
- Motorcycle night-ride semantic segmentation dataset, CC BY 4.0
- Ultralytics YOLOv8 (AGPL-3.0), PyTorch, OpenCV, NumPy

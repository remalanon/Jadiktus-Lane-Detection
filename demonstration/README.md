# Demonstration evidence

## Computer Vision screenshots
- Midterm motorcycle frames: `straight_01_annotated.jpg`, `left_01_annotated.jpg`, `right_01_annotated.jpg`, `right_02_annotated.jpg`, `straight_02_annotated.jpg`
- Final held-out predictions from `models/best.onnx`: [`results/final/`](../results/final/)
- Final 50 unseen annotated frames: [`results/unseen/`](../results/unseen/)

## Photographs of the completed robot
| File | View |
|---|---|
| [`pictures/robot_front.jpg`](pictures/robot_front.jpg) | Front of the 4WD robot with the phone mounted |
| [`pictures/robot_side.jpg`](pictures/robot_side.jpg) | Side view of the chassis, motors, power switch, and electronics |
| [`pictures/camera_mount.jpg`](pictures/camera_mount.jpg) | Phone holder, camera ball mount, and power switch |
| [`pictures/electronics.jpg`](pictures/electronics.jpg) | ESP32, L298N driver, wiring, and battery pack |
| [`pictures/robot_side_2.jpg`](pictures/robot_side_2.jpg) | Opposite side view |
| [`pictures/robot_rear.jpg`](pictures/robot_rear.jpg) | Rear / top view of the battery pack and phone |
| [`pictures/electronics_2.jpg`](pictures/electronics_2.jpg) | Second side electronics shot |
| [`pictures/robot_side_3.jpg`](pictures/robot_side_3.jpg) | Extra side view |
| [`pictures/robot_side_4.jpg`](pictures/robot_side_4.jpg) | Extra three-quarter view |
| [`pictures/robot_side_5.jpg`](pictures/robot_side_5.jpg) | Extra side view with power switch |
| [`wiring_diagram_team.png`](wiring_diagram_team.png) | Actual 4WD wiring: ESP32 DevKit, L298N, motors, and 2× 18650 pack |

## Wiring diagram
![Team Jadiktus 4WD robot wiring diagram](wiring_diagram_team.png)

The blue ENB wire from the L298N goes to G23 of the ESP32 DevKit.

## Videos
Store large videos externally and paste the links:

| Video | Link |
|---|---|
| Test 1: Figure-8 line detection and tracking | [add link] |
| Test 2: Specialization 7 lane and road-mark following | [add link] |
| SEE → DECIDE → ACT screen recording | [add link] |

## Notes
The live Final demo used `models/best.onnx`. The phone camera, laptop, and ESP32 shared a 2.4 GHz network from a COMFAST CF-E314N access point. Robot photographs are in `pictures/`. Test videos still need to be added by the group.

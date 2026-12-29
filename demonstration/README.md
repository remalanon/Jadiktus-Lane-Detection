# Demonstration evidence

## Computer Vision screenshots
- Midterm motorcycle frames: `straight_01_annotated.jpg`, `left_01_annotated.jpg`, `right_01_annotated.jpg`, `right_02_annotated.jpg`, `straight_02_annotated.jpg`
- Final held-out predictions from `models/best.onnx`: [`results/final/`](../results/final/)
- Final 50 unseen annotated frames: [`results/unseen/`](../results/unseen/)

## Photographs of the completed robot
![Front of the 4WD robot](pictures/robot_front.jpg)

![Side view](pictures/robot_side.jpg)

![Camera mount](pictures/camera_mount.jpg)

![Electronics](pictures/electronics.jpg)

![Rear view](pictures/robot_rear.jpg)

![Opposite side](pictures/robot_side_2.jpg)

![Electronics, second view](pictures/electronics_2.jpg)

![Extra side view](pictures/robot_side_3.jpg)

![Extra three-quarter view](pictures/robot_side_4.jpg)

![Extra side view with the power switch](pictures/robot_side_5.jpg)

## Wiring diagram
![Team Jadiktus 4WD robot wiring diagram](wiring_diagram_team.png)

The blue ENB wire from the L298N goes to G23 of the ESP32 DevKit.

## Videos
| Video | Link |
|---|---|
| Autonomous lane tracking demo | [`autonomous_lane_tracking_demo.mp4`](autonomous_lane_tracking_demo.mp4) |
| Test 1: Figure-8 line detection and tracking | [add link if another clip is sent] |
| Test 2: extra lane and road-mark clip | [add link if another clip is sent] |

<video src="https://raw.githubusercontent.com/remalanon/Jadiktus-Lane-Detection/main/demonstration/autonomous_lane_tracking_demo.mp4" controls playsinline width="100%">
  <a href="autonomous_lane_tracking_demo.mp4">Play the autonomous lane tracking demo</a>
</video>

## Final report
The submitted report is [`../report/Jadiktus_Final_Project_Report.pdf`](../report/Jadiktus_Final_Project_Report.pdf).

## Notes
The live Final demo used `models/best.onnx`. The phone camera, laptop, and ESP32 shared a 2.4 GHz network from a COMFAST CF-E314N access point. Robot photographs are shown above.

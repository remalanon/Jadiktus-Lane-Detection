# Robot control (Final)

This folder is the Final SEE → DECIDE → ACT stack.

| File | Role |
|---|---|
| `robot_host.py` | Control Station: camera, YOLO, lane/line decision, PID, UDP |
| `robot_settings.json` | Saved camera, ESP32, ROI, and PID values |
| `esp32_robot/esp32_robot.ino` | ESP32 UDP motor firmware with 400 ms failsafe |

The same host program is also available at the repository root as `robot_host.py`. The demonstrated model is `models/best.onnx` (5 classes, 640×640).

## Hardware
- 4WD chassis with four TT motors
- L298N / HW-095 driver
- ESP32, UDP port 4210
- Android phone IP Webcam, 2.4 GHz only
- COMFAST CF-E314N access point
- Host laptop running `robot_host.py`

The phone, ESP32, and laptop must share the same 2.4 GHz network. The ESP32 and the phone camera do not support 5 GHz.

## Wiring
![Team Jadiktus 4WD robot wiring diagram](../../demonstration/wiring_diagram_team.png)

The actual robot wiring is the team diagram above.

| Signal | ESP32 DevKit pin | L298N |
|---|---|---|
| Left PWM | G27 | ENA |
| Left direction | G26 / G25 | IN1 / IN2 |
| Right direction | G14 / G13 | IN3 / IN4 |
| Right PWM | G23 | ENB |
| Logic power | V5 | 5V |
| Ground | GND | GND |

The blue ENB wire from the L298N goes to G23. The 2× 18650 pack feeds L298N 12V through the power switch. Left motors share OUT1/OUT2. Right motors share OUT3/OUT4.

## Setup
1. Copy `esp32_robot/wifi_secrets.h.example` to `esp32_robot/wifi_secrets.h` and enter the 2.4 GHz network.
2. Flash `esp32_robot.ino` with ESP32 Arduino Core 3.x.
3. Put the phone, ESP32, and laptop on the same network.
4. Install host packages: `pip install -r requirements.txt`
5. Run `python robot_host.py`
6. Connect the camera, enter the ESP32 IP, load `models/best.onnx`, then switch to Autonomous.

## Safety
- Spacebar or the red button is E-STOP.
- If UDP commands stop for 400 ms, the ESP32 stops the motors.
- If the camera stalls in Autonomous mode, the host sends stop.
- Manual keys are ignored while Autonomous is selected.

## Commands
```
D,<left>,<right>   signed wheel speeds -255..255
S                  stop
P                  ping, reply PONG,<failsafe>,<rssi>,<uptime_s>
```

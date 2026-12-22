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
| Signal | ESP32 pin |
|---|---|
| Left direction IN1 / IN2 | GPIO 26 / 27 |
| Left PWM ENA | GPIO 25 |
| Right direction IN3 / IN4 | GPIO 14 / 13 |
| Right PWM ENB | GPIO 33 |

Remove the ENA/ENB jumper caps. GPIO 12 is avoided because it is a boot strapping pin.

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

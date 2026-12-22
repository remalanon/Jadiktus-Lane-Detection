# Trained models

The Final demonstration used **`best.onnx`**.

| Item | Value |
|---|---|
| Architecture | YOLOv8n-seg |
| Demo file | `best.onnx`, input 1×3×640×640 |
| Checkpoint | `best.pt` |
| Classes | 0 divider-line, 1 dotted-line, 2 double-line, 3 road-sign-line, 4 solid-line |
| Export | 18 December 2026, 11:31 PM Philippine time |
| Test mask / box mAP50 | 0.666 / 0.738 on 112 held-out images |

This ONNX file outputs five classes. The dataset folder also has `lane` and `line` training labels, and this checkpoint does not predict them.

## Load and use
```python
from ultralytics import YOLO
model = YOLO("models/best.onnx", task="segment")
result = model.predict("image.jpg", conf=0.35)[0]
print(model.names)
```

The Control Station loads `models/best.onnx` by default:

```bash
python robot_host.py
```

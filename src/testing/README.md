# Testing

The demonstrated model is `models/best.onnx`, 5 classes, 640×640.

## Model evaluation
```bash
python src/testing/evaluate_model.py --model models/best.onnx
```
This writes metrics and plots under `results/final/`. The submitted numbers in `results/final/metrics.json` were measured on the held-out 112-image test split and the 153-image validation split at imgsz 640.

The paired checkpoint can be evaluated with:

```bash
python src/testing/evaluate_model.py --model models/best.pt
```

## Decision-logic checks
```bash
python src/testing/test_decision.py
```
These tests cover lane centering, single-boundary fallback, line tracking, PID wheel mixing, and straight / left-curve / right-curve masks.

## Unseen 50-image run
```bash
python src/testing/run_unseen.py --model models/best.onnx --limit 50
```
Annotated frames and `unseen_results.csv` are written to `results/unseen/`.

## Own-footage qualitative test
Name files `straight_01.jpg`, `left_01.jpg`, `right_01.jpg`, then run:

```bash
python src/vision/demo_yolo.py --source own_frames/ --rotate none --model models/best.onnx --out_dir results/midterm/own_frames --no_display
```

## Live robot tests
- Test 1: Figure-8 line tracking, Autopilot mode **Line**
- Test 2: specialization lane following on straight, left-curve, and right-curve courses, Autopilot mode **Lane**

Record videos and place the links in `demonstration/README.md`.

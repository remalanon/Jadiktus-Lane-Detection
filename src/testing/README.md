# Testing

- **Demonstrated model:** `models/best.onnx`, 5 classes, 640×640. Test and validation scores are in `results/final/metrics.json`.
- **Training notebook evaluation** is in section 6 of `../training/Jadiktus_lane_colab_v2.ipynb`.
- **Own-footage test** uses the demo's folder mode (name files `straight_01.jpg`, `left_01.jpg`, `right_01.jpg`, ...):

  ```
  python src/vision/demo_yolo.py --source own_frames/ --rotate none --model models/best.pt --out_dir results/midterm/own_frames
  ```
  It prints the true vs. estimated road pattern for each frame and writes `results.csv`.

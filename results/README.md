# Results

| Folder | Contents |
|---|---|
| `final/` | Test-split curves and sample predictions for the demonstrated `models/best.onnx` |
| `unseen/` | 50 held-out test images annotated with the demo ONNX model |
| `midterm/` | Midterm confusion matrix and sample predictions |
| `test_1/` | Place Figure-8 screenshots or logs here |
| `test_2/` | Place specialization-course screenshots or logs here |

`results/final/metrics.json` records the Ultralytics validation scores for `models/best.onnx`.
`results/unseen/unseen_results.csv` records detections, steering decisions, and road-pattern estimates for the 50-image unseen run.

Re-run evaluation with `python src/testing/evaluate_model.py --model models/best.onnx`.
Re-run the unseen sample with `python src/testing/run_unseen.py --model models/best.onnx --limit 50`.

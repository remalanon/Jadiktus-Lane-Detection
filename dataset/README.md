# Dataset

The structured YOLO-seg copy used for training is stored in [`lane_yolo/`](../lane_yolo/). Images were not collected by the team.

## Sources
1. **JPJ** by bestgetsbetter (2023), Roboflow Universe, CC BY 4.0  
   https://universe.roboflow.com/bestgetsbetter/jpj  
   Mirror: Kaggle `sovitrath/road-lane-instance-segmentation`  
   https://www.kaggle.com/datasets/sovitrath/road-lane-instance-segmentation  
   1,133 road-scene images with COCO polygon masks. This is the midterm benchmark and remains the validation/test source.

2. **DataCluster Labs road-line photos**, Kaggle  
   `dataclusterlabs/lane-detection-road-line-detection-image-dataset`  
   https://www.kaggle.com/datasets/dataclusterlabs/lane-detection-road-line-detection-image-dataset  
   34 smartphone photos added to **training only**. Bounding boxes were converted to stripe polygons.

3. **Motorcycle night-ride semantic segmentation**, Kaggle, CC BY 4.0  
   `sadhliroomyprime/motorcycle-night-ride-semantic-segmentation`  
   200 low-angle frames added to **training only**. `Road` became class `lane`; `Lane Mark` became class `line`.

The team's own midterm motorcycle footage was used only for qualitative demonstration. It is not part of the labeled training set.

## Target classes
| ID | Class | Role |
|---|---|---|
| 0 | divider-line | painted divider |
| 1 | dotted-line | broken lane mark |
| 2 | double-line | double continuous line |
| 3 | road-sign-line | pavement symbol / painted sign |
| 4 | solid-line | continuous edge or lane line |
| 5 | lane | drivable road area from a low camera |
| 6 | line | low-angle painted mark |

The JPJ class `random-line` is excluded and treated as background.

The demonstrated Final model, [`models/best.onnx`](../models/best.onnx), outputs classes 0–4 only. Classes `lane` and `line` are present in the training labels, and that checkpoint does not predict them. Validation and testing stay JPJ-only so the five required classes remain comparable with the midterm.

## Splits
| Split | Images | Contents |
|---|---|---|
| Training | 1,102 | 868 JPJ + 34 DataCluster + 200 motorcycle |
| Validation | 153 | JPJ only, stratified, seed 1 |
| Testing | 112 | JPJ `val2017`, never used for training or model selection |
| Unseen Final sample | 50 | first 50 held-out test images, annotated in [`results/unseen/`](../results/unseen/) |

## Instances per class
| Split | divider | dotted | double | road-sign | solid | lane | line | Total |
|---|---|---|---|---|---|---|---|---|
| Training | 335 | 5,071 | 108 | 213 | 1,525 | 629 | 504 | 8,385 |
| Validation | 61 | 904 | 21 | 33 | 261 | 0 | 0 | 1,280 |
| Testing | 26 | 621 | 4 | 24 | 203 | 0 | 0 | 878 |
| Total | 422 | 6,596 | 133 | 270 | 1,989 | 629 | 504 | 10,543 |

Six classes exceed the Final 150-sample requirement. **double-line remains below 150** (133 instances in 77 images). Its test metrics use only 4 instances and are not reliable.

## How to rebuild
The midterm notebook [`src/training/Jadiktus_lane_colab_v2.ipynb`](../src/training/Jadiktus_lane_colab_v2.ipynb) downloads the JPJ Kaggle mirror and writes the original 5-class split. The Final `lane_yolo/` folder in this repository already includes the extra DataCluster and motorcycle training images.

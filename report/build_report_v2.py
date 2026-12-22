#!/usr/bin/env python3
"""Build the Version 2 Final project report for Team Jadiktus."""

from io import BytesIO
from pathlib import Path

from PIL import Image
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "report" / "Jadiktus_Final_Project_Report_v2.docx"
FIG = ROOT / "report" / "figures"


def set_run_font(run, size=12, bold=False, italic=False, color=None):
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = RGBColor(*color)


def shade(cell, hex_color):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), hex_color)
    shd.set(qn("w:val"), "clear")
    tcPr.append(shd)


def set_cell_border(cell):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "4")
        el.set(qn("w:color"), "1F2937")
        tcBorders.append(el)
    tcPr.append(tcBorders)


class Report:
    def __init__(self):
        self.doc = Document()
        for section in self.doc.sections:
            section.top_margin = Cm(2.54)
            section.bottom_margin = Cm(2.54)
            section.left_margin = Cm(2.54)
            section.right_margin = Cm(2.54)
        style = self.doc.styles["Normal"]
        style.font.name = "Times New Roman"
        style.font.size = Pt(12)
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")

    def p(self, text, *, size=12, bold=False, italic=False, align="justify", space_after=8, first_line=True):
        para = self.doc.add_paragraph()
        para.alignment = {
            "justify": WD_ALIGN_PARAGRAPH.JUSTIFY,
            "center": WD_ALIGN_PARAGRAPH.CENTER,
            "left": WD_ALIGN_PARAGRAPH.LEFT,
        }[align]
        para.paragraph_format.space_after = Pt(space_after)
        para.paragraph_format.space_before = Pt(0)
        para.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        if first_line and align == "justify":
            para.paragraph_format.first_line_indent = Cm(0.75)
        run = para.add_run(text)
        set_run_font(run, size=size, bold=bold, italic=italic)
        return para

    def h(self, text, level=1):
        para = self.doc.add_paragraph()
        para.alignment = WD_ALIGN_PARAGRAPH.LEFT
        para.paragraph_format.space_before = Pt(14 if level == 1 else 10)
        para.paragraph_format.space_after = Pt(6)
        para.paragraph_format.first_line_indent = Cm(0)
        run = para.add_run(text)
        set_run_font(run, size=14 if level == 1 else 12, bold=True)
        return para

    def bullet(self, text):
        para = self.doc.add_paragraph()
        para.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        para.paragraph_format.left_indent = Cm(1.0)
        para.paragraph_format.first_line_indent = Cm(0)
        para.paragraph_format.space_after = Pt(3)
        run = para.add_run("•  " + text)
        set_run_font(run, size=12)
        return para

    def caption(self, text):
        return self.p(text, size=11, italic=True, align="center", space_after=10, first_line=False)

    def figure(self, path, width=6.1):
        path = Path(path)
        if not path.exists():
            self.p(f"[Missing figure: {path.name}]", italic=True, align="center", first_line=False)
            return
        para = self.doc.add_paragraph()
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        para.paragraph_format.space_after = Pt(4)
        run = para.add_run()
        image = Image.open(path)
        is_diagram = path.suffix.lower() == ".png"
        if is_diagram:
            if image.mode == "P":
                image = image.convert("RGBA")
            elif image.mode not in ("RGB", "RGBA", "L"):
                image = image.convert("RGB")
        elif image.mode not in ("RGB", "L"):
            image = image.convert("RGB")
        max_w = 1800 if is_diagram else 1600
        if image.width > max_w:
            ratio = max_w / image.width
            image = image.resize((max_w, int(image.height * ratio)), Image.Resampling.LANCZOS)
        buf = BytesIO()
        if is_diagram:
            image.save(buf, format="PNG", optimize=True)
        else:
            image.save(buf, format="JPEG", quality=82, optimize=True)
        buf.seek(0)
        run.add_picture(buf, width=Inches(width))

    def table(self, headers, rows, caption):
        self.caption(caption)
        table = self.doc.add_table(rows=1 + len(rows), cols=len(headers))
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = True
        for i, head in enumerate(headers):
            cell = table.rows[0].cells[i]
            cell.text = ""
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(head)
            set_run_font(run, size=10, bold=True, color=(255, 255, 255))
            shade(cell, "1E3A5F")
            set_cell_border(cell)
        for r, row in enumerate(rows, start=1):
            for c, value in enumerate(row):
                cell = table.rows[r].cells[c]
                cell.text = ""
                p = cell.paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c == 0 else WD_ALIGN_PARAGRAPH.CENTER
                run = p.add_run(str(value))
                set_run_font(run, size=10)
                if r % 2 == 0:
                    shade(cell, "E8EEF6")
                set_cell_border(cell)
        self.doc.add_paragraph()

    def save(self):
        self.doc.save(OUT)
        print("wrote", OUT)


def build():
    r = Report()

    r.p("FINAL PROJECT REPORT", size=20, bold=True, align="center", first_line=False, space_after=2)
    r.p("Version 2  ·  Final Submission", size=14, bold=True, align="center", first_line=False, space_after=10)
    r.p("Submitted as a requirement for the course", align="center", first_line=False, space_after=0)
    r.p("Computer Vision", size=14, bold=True, align="center", first_line=False, space_after=8)
    r.p("Group Project Specialization", align="center", first_line=False, space_after=0)
    r.p("Specialization 7 – Lane and Road-Mark Detection", size=13, bold=True, align="center", first_line=False, space_after=10)
    r.p("Team Jadiktus", size=14, bold=True, align="center", first_line=False, space_after=4)
    r.p("GitHub Repository:", align="center", first_line=False, space_after=0)
    r.p("https://github.com/remalanon/Jadiktus-Lane-Detection", align="center", first_line=False, space_after=10)
    r.p("Prepared by:", align="center", first_line=False, space_after=2)
    for name in [
        "MALANON, Remar",
        "ATIENZA, Lawrence",
        "ORTINERO, Frederick",
        "RAÑA, Mark Vincent",
        "PARRO, Carl Gerald",
        "MORANDARTE, John Careal",
    ]:
        r.p(name, align="center", first_line=False, space_after=0)
    r.p("BS Computer Science – A", align="center", first_line=False, space_after=10)
    r.p("Submitted to:", align="center", first_line=False, space_after=0)
    r.p("GULANE, Elena Clarexe", bold=True, align="center", first_line=False, space_after=0)
    r.p("Course Instructor", align="center", first_line=False, space_after=0)
    r.p("Camarines Sur Polytechnic Colleges", align="center", first_line=False, space_after=0)
    r.p("College of Computer Studies", align="center", first_line=False, space_after=12)

    r.h("1. INTRODUCTION")
    r.h("1.1 Project Overview", 2)
    r.p("This Final project extends Team Jadiktus’s midterm lane-segmentation system into a vision-based autonomous 4WD robot for Specialization 7. The midterm system could see and recognize road markings. The Final system must SEE, DECIDE, and ACT: live camera frames are segmented, the lane or painted line is converted into a steering decision, and the motor controller drives the wheels without manual steering.")
    r.p("The demonstration model is models/best.onnx, a 5-class YOLOv8n-seg network exported at 640×640 on 18 December 2026. A host laptop runs the Jadiktus Robot Control Station. A chassis-mounted Android phone supplies live frames. The Control Station estimates the steering target and road pattern, mixes left and right wheel speeds with a PID controller, and sends UDP commands to the onboard controller. Version 2 of this report adds the completed robot photographs, the actual wiring diagram, and expanded tables with explanations.")

    r.h("1.2 Problem Description", 2)
    r.p("A lane-following robot must know where the lane or target marking is relative to its camera axis and must keep updating that estimate as the scene changes. Road markings are thin, broken, partly occluded, and different in type. A low robot camera also sees the road from a different height than the public dashcam images used at midterm. Closing the loop adds further problems: camera-buffer lag, motor dead zone, dashed-line dropouts, and the need to stop if Wi-Fi or vision fails.")

    r.h("1.3 Project Objectives", 2)
    r.p("General objective: design, train, evaluate, and deploy a vision-based autonomous 4WD robot that detects lane and road markings and follows them from live camera input.")
    r.bullet("Keep separate training, validation, and testing sets and add Final unseen evaluation samples.")
    r.bullet("Retrain and evaluate YOLOv8n-seg with precision, recall, F1, mAP50, mAP50-95, and a confusion matrix.")
    r.bullet("Implement lane-centering and line-tracking decision logic, including a fallback when one boundary is missing.")
    r.bullet("Classify straight, left-curve, and right-curve geometry when both boundaries can be tracked.")
    r.bullet("Integrate camera, model, PID control, motor firmware, motor driver, E-STOP, and a hardware watchdog.")

    r.h("1.4 Scope and Limitations", 2)
    r.p("The five classes recognized by the demonstrated model are divider-line, dotted-line, double-line, road-sign-line, and solid-line. The training folder also contains lane and line labels from a low-angle motorcycle dataset. Those labels are not outputs of models/best.onnx. The JPJ class random-line remains background.")
    r.p("The operating scope is indoor or outdoor marked tracks for Test 1 (Figure-8 line tracking) and Test 2 (straight, left-curve, and right-curve lane following), plus held-out road images. double-line still has only 133 instances, below the Final 150-sample target. Robot photographs and the wiring diagram are included in this version. Demonstration videos still need public links in the GitHub repository.")
    r.p("A further limitation is the offloaded design. Vision and decision-making run on the laptop, while the phone camera and the onboard controller only exchange data over Wi-Fi. The controller and the Android phone used as the IP camera support 2.4 GHz only, so the system cannot move to 5 GHz. A COMFAST CF-E314N access point was used to keep the three devices on one network, but the 2.4 GHz link still struggled and can fail depending on the surrounding environment, interference, and distance.")

    r.h("1.5 Group Project Specialization", 2)
    r.p("Team Jadiktus is assigned Specialization 7 — Lane and Road-Mark Detection. The Final test requires two autonomous missions driven by camera feedback: Test 1, Figure-8 line detection and tracking, and Test 2, lane and road-mark detection with lane-center estimation, straight / left / right pattern recognition, and autonomous steering.")

    r.h("2. SYSTEM DESIGN AND ARCHITECTURE")
    r.h("2.1 Overall System Architecture", 2)
    r.p("Computation is split across three nodes on a shared 2.4 GHz Wi-Fi network created with a COMFAST CF-E314N access point: the Android phone camera, the host laptop, and the onboard motor controller. Figure 1 shows the completed robot. Because vision is offloaded to the laptop, every camera frame and every motor command depends on that 2.4 GHz link.")
    r.figure(ROOT / "demonstration/pictures/robot_front.jpg", 4.6)
    r.caption("Figure 1. Completed Jadiktus 4WD robot with the phone camera mounted on the chassis.")
    r.table(
        ["Stage", "Device", "What happens"],
        [
            ["SEE", "Android phone on the chassis", "Captures live road frames and streams them over 2.4 GHz Wi-Fi"],
            ["DECIDE", "Team laptop", "Runs YOLOv8n-seg, computes steering error and road pattern, and applies PID"],
            ["ACT", "Onboard controller + L298N", "Receives UDP wheel commands and drives the four TT motors"],
        ],
        "Table 1. SEE → DECIDE → ACT responsibilities of the Final robot.",
    )
    r.p("Table 1 shows that no single board does the whole job. The phone only sees. The laptop decides. The controller and motor driver act. This split keeps the vision model on a laptop CPU or GPU, but it also means the robot stops being autonomous if the Wi-Fi link fails.")

    r.h("2.2 System and Computer Vision Workflow", 2)
    r.p("Offline, the training notebook downloads the public datasets, converts annotations to YOLO segmentation format, trains YOLOv8n-seg, evaluates the held-out splits, and exports best.pt and best.onnx. Online, each control cycle is:")
    r.bullet("Capture the newest camera frame and discard older buffered frames.")
    r.bullet("Optionally rotate the frame and crop the road region of interest.")
    r.bullet("Run the 5-class segmentation model and keep detections above the confidence threshold.")
    r.bullet("Build a steering target from lane boundaries, a single visible boundary, or a painted line.")
    r.bullet("Estimate the road pattern from near, mid, and far band centers when both boundaries can be tracked.")
    r.bullet("Smooth the lateral error, compute the PID output, reduce speed in turns, and mix left/right wheel commands.")
    r.bullet("Send D,<left>,<right> over UDP at 20 Hz. If the line is lost, hold briefly, then stop or search.")
    r.bullet("The controller maps the command to PWM and stops the motors if commands cease for 400 ms.")

    r.h("2.3 Hardware Components", 2)
    r.table(
        ["Component", "Specification", "Role"],
        [
            ["4WD chassis", "Differential skid-steer platform", "Mechanical base"],
            ["DC motors", "4× TT gear motors, left pair and right pair", "Propulsion and steering"],
            ["Motor driver", "L298N / HW-095, ENA/ENB jumpers removed", "PWM power stage"],
            ["Controller", "ESP32 DevKit, UDP port 4210", "Motor commands and failsafe"],
            ["Camera", "Android phone running IP Webcam, 2.4 GHz only", "Live visual input"],
            ["Access point", "COMFAST CF-E314N, 2.4 GHz", "Shared network for phone, laptop, and controller"],
            ["Power", "2× 18650 pack, 7.4–8.4 V, with power switch", "Untethered motor and logic supply"],
            ["Host PC", "Team laptop", "Vision, decision, GUI"],
            ["Training GPU", "NVIDIA RTX A5000", "Model training"],
        ],
        "Table 2. Hardware used by the Final robot.",
    )
    r.p("Table 2 lists every physical part that takes part in the Final demonstration. The phone is the only camera. The 2× 18650 pack supplies the L298N through a power switch. The L298N 5V pin powers the ESP32 DevKit. The four TT motors are paired by side so the robot steers by differential speed.")
    r.figure(ROOT / "demonstration/pictures/robot_side.jpg", 5.4)
    r.caption("Figure 2. Side view of the chassis, motors, power switch, and onboard electronics.")
    r.figure(ROOT / "demonstration/pictures/camera_mount.jpg", 4.4)
    r.caption("Figure 3. Phone holder and camera mount. The phone is the live vision sensor.")
    r.figure(ROOT / "demonstration/pictures/electronics.jpg", 4.4)
    r.caption("Figure 4. Top view of the ESP32 DevKit, L298N driver, jumper wiring, and 2× 18650 pack.")

    r.h("2.4 Actual Wiring", 2)
    r.p("Figure 5 is the team wiring diagram of the completed robot. The blue ENB lead from the L298N goes to G23 of the ESP32 DevKit. That connection is the actual wiring used on the robot.")
    r.figure(ROOT / "demonstration/wiring_diagram_team.png", 6.2)
    r.caption("Figure 5. Team Jadiktus 4WD robot wiring diagram.")
    r.table(
        ["Signal", "From", "To", "Explanation"],
        [
            ["Battery +", "2× 18650 pack", "Power switch, then L298N 12V", "Motor supply. The switch cuts pack power to the driver."],
            ["Battery − / GND", "2× 18650 pack", "L298N GND and ESP32 GND", "Common ground so PWM and direction signals share a reference."],
            ["Logic 5V", "L298N 5V", "ESP32 V5", "The driver regulator powers the controller after the pack is switched on."],
            ["ENA", "ESP32 G27", "L298N ENA", "Left-side PWM speed. The ENA jumper cap is removed."],
            ["IN1", "ESP32 G26", "L298N IN1", "Left-side direction bit 1."],
            ["IN2", "ESP32 G25", "L298N IN2", "Left-side direction bit 2."],
            ["IN3", "ESP32 G14", "L298N IN3", "Right-side direction bit 1."],
            ["IN4", "ESP32 G13", "L298N IN4", "Right-side direction bit 2."],
            ["ENB", "ESP32 G23", "L298N ENB", "Right-side PWM speed. This is the blue wire on the actual robot."],
            ["Left motors", "L298N OUT1 / OUT2", "Motor 1 front-left and Motor 3 rear-left", "Both left motors share one driver channel and turn together."],
            ["Right motors", "L298N OUT3 / OUT4", "Motor 2 front-right and Motor 4 rear-right", "Both right motors share the second driver channel and turn together."],
        ],
        "Table 3. Actual wiring of the Final robot, with explanation of each connection.",
    )
    r.p("Table 3 is the pin and power map of the robot as built. Direction pins only choose forward, reverse, or coast. Speed pins ENA and ENB carry PWM. Because the left pair shares OUT1/OUT2 and the right pair shares OUT3/OUT4, the chassis steers like a differential robot: a higher right-side speed turns the robot left, and a higher left-side speed turns it right. The phone camera is not wired to the controller. It sends frames over Wi-Fi.")

    r.h("2.5 Software and Development Tools", 2)
    r.table(
        ["Tool", "Use"],
        [
            ["Python 3", "Control Station, evaluation, and test scripts"],
            ["Ultralytics YOLOv8", "Training, validation, ONNX export, and inference"],
            ["ONNX Runtime", "CPU inference of the demonstration model best.onnx"],
            ["OpenCV / NumPy", "Capture, crop, mask rasterization, and drawing"],
            ["Tkinter / Pillow", "Control Station GUI"],
            ["Arduino IDE, ESP32 Core 3.x", "UDP firmware and PWM motor control"],
        ],
        "Table 4. Software used in the Final system.",
    )
    r.p("Table 4 separates training tools from live-control tools. Training and export happen offline. During the demonstration the laptop only needs Python, Ultralytics or ONNX Runtime, OpenCV, and the Control Station.")

    r.h("3. DATASET")
    r.h("3.1 Dataset Description", 2)
    r.p("The midterm JPJ dataset of 1,133 images was retained. For the Final stage the training split was expanded with 34 DataCluster phone photos and 200 low-angle motorcycle frames. The structured Final dataset contains 1,367 images and 10,543 polygon instances. Validation (153) and testing (112) remain JPJ-only so the five required classes stay comparable with the midterm.")

    r.h("3.2 Target Classes / Categories", 2)
    r.table(
        ["ID", "Class", "Total instances", "Train instances", "Role"],
        [
            ["0", "divider-line", "422", "335", "Boundary"],
            ["1", "dotted-line", "6,596", "5,071", "Boundary"],
            ["2", "double-line", "133", "108", "Boundary"],
            ["3", "road-sign-line", "270", "213", "Road-mark recognition"],
            ["4", "solid-line", "1,989", "1,525", "Boundary / track line"],
            ["5", "lane", "629", "629", "Training label only"],
            ["6", "line", "504", "504", "Training label only"],
        ],
        "Table 5. Final target classes.",
    )
    r.p("Table 5 shows the seven labels stored in lane_yolo/. The demonstrated ONNX file outputs only classes 0 to 4. Classes lane and line remain in the training folder, but models/best.onnx does not predict them. Six labels exceed 150 instances. double-line remains at 133 instances and is the weakest required class.")

    r.h("3.3 Dataset Collection and Source", 2)
    r.bullet("JPJ, bestgetsbetter, 2023, Roboflow Universe, CC BY 4.0, obtained through the Kaggle mirror road-lane-instance-segmentation.")
    r.bullet("DataCluster Labs lane-detection / road-line dataset on Kaggle. Bounding boxes were converted to stripe polygons and added only to training.")
    r.bullet("Motorcycle night-ride semantic segmentation, Kaggle, CC BY 4.0. Road and Lane Mark masks were converted to lane and line and added only to training.")
    r.p("The team’s motorcycle footage from the midterm was used for qualitative demonstration and was not used as labeled training data.")

    r.h("3.4 Dataset Distribution", 2)
    r.p("dotted-line dominates the JPJ benchmark. The demonstrated model outputs the five required classes. double-line remains at 133 instances.")
    r.table(
        ["Split", "Images", "Share", "Purpose"],
        [
            ["Training", "1,102", "80.6%", "Train, including extra lane and line labels"],
            ["Validation", "153", "11.2%", "Monitor training and select best.pt"],
            ["Testing", "112", "8.2%", "Held-out quantitative evaluation"],
            ["Unseen Final sample", "50", "—", "Held-out test images run with best.onnx"],
        ],
        "Table 6. Image distribution.",
    )
    r.p("Table 6 keeps testing images out of training and model selection. The 50-image unseen sample is taken from the held-out test split, so those frames were never used to train or choose the checkpoint.")
    r.table(
        ["Split", "divider", "dotted", "double", "road-sign", "solid", "lane", "line"],
        [
            ["Training", "335", "5,071", "108", "213", "1,525", "629", "504"],
            ["Validation", "61", "904", "21", "33", "261", "0", "0"],
            ["Testing", "26", "621", "4", "24", "203", "0", "0"],
        ],
        "Table 7. Instances per class in each split.",
    )
    r.p("Table 7 shows why dotted-line and solid-line dominate the scores. The test split has only 4 double-line instances, so that class score is not stable.")

    r.h("3.5 Dataset Preparation and Preprocessing", 2)
    r.bullet("JPJ images were split by source file name. Seed 1 kept at least 10 validation images for every required class.")
    r.bullet("The original JPJ validation part, 112 images, was reserved as the testing set.")
    r.bullet("DataCluster boxes were reduced to bright or yellow stripe contours so asphalt inside the box was not labeled as paint.")
    r.bullet("Motorcycle polygons were simplified and written as YOLO segmentation labels.")
    r.bullet("Training augmentation included mosaic, HSV jitter, ±10° rotation, scale, translation, horizontal flip, and random erasing.")

    r.h("4. COMPUTER VISION AND CONTROL METHODOLOGY")
    r.h("4.1 Computer Vision and Control Approach", 2)
    r.p("Perception uses instance segmentation because a mask follows a thin lane mark more closely than a bounding box. Decision-making is geometric: the enabled masks are merged, a target x-position is measured in the near band, and the lateral error drives a PID controller. The same model supports Lane mode for Test 2 and Line mode for Test 1.")

    r.h("4.2 Image Processing / Preprocessing", 2)
    r.table(
        ["Step", "Setting", "Purpose"],
        [
            ["Latest-frame buffer", "Capture thread, buffer size 1", "Reduce camera lag"],
            ["Rotation", "none / cw / ccw / 180", "Keep the road upright"],
            ["ROI crop", "Robot default 40%–100% of frame height", "Focus on the near road"],
            ["Model input", "Demo ONNX 640×640", "Match the exported demonstration model"],
        ],
        "Table 8. Real-time preprocessing.",
    )
    r.p("Table 8 is the live camera path. The buffer of size 1 is important: an IP camera can queue old frames, and a stale frame would make the robot steer from the past. The ROI crop removes the far sky and keeps the near road where the steering target is measured.")

    r.h("4.3 Model / Algorithm", 2)
    r.p("The demonstrated perception network is the 5-class YOLOv8n-seg file models/best.onnx. It uses a fixed 640×640 input and was exported on 18 December 2026 at 11:31 PM Philippine time. It recognizes divider-line, dotted-line, double-line, road-sign-line, and solid-line. It does not output the lane or line labels that appear in the training folder.")

    r.h("4.4 Model Training / Development", 2)
    r.table(
        ["Setting", "Value"],
        [
            ["Initialization", "yolov8n-seg.pt, COCO pretrained"],
            ["Data", "lane_yolo labels; demo ONNX outputs 5 classes"],
            ["Batch / image size", "16 / 640"],
            ["Optimizer", "AdamW selected automatically"],
            ["Augmentation", "mosaic, HSV-V 0.5, rotation ±10°, scale 0.5, flip 0.5, erasing 0.4"],
            ["Exported demo model", "best.onnx, 5 classes, imgsz 640"],
        ],
        "Table 9. Final training configuration.",
    )
    r.p("Table 9 records the training setup that produced the paired checkpoint. The live robot loads the exported ONNX file, not the training script.")

    r.h("4.5 Vision, Decision, and Motor Parameters", 2)
    r.table(
        ["Parameter", "Value", "Function"],
        [
            ["Confidence", "0.35", "Drop weak fragments"],
            ["Demo model size", "640", "Fixed ONNX input used in the demo"],
            ["ROI / steering band", "0.40–1.00 / 0.35", "Near-road crop and near-band target"],
            ["Lane half-width", "0.30", "Fallback if only one boundary is visible"],
            ["Error smoothing", "0.6 new + 0.4 previous", "Reduce jitter"],
            ["PID", "Kp 0.80, Ki 0.00, Kd 0.05", "Steer toward the target"],
            ["Base speed / turn slowdown", "100 / 0.50", "Slow down on large errors"],
            ["Line-lost hold", "0.40 s", "Coast across short gaps"],
            ["UDP / failsafe", "20 Hz / 400 ms", "Heartbeat and motor cutoff"],
            ["PWM dead zone", "MIN_PWM 90", "Overcome stall at low duty cycle"],
        ],
        "Table 10. Tuned Final parameters.",
    )
    r.p("Table 10 is the live control setting used by the Control Station and firmware. Confidence 0.35 removes weak fragments. The half-width 0.30 keeps a target when only one lane edge is visible. The 400 ms failsafe stops the motors if UDP commands stop arriving.")

    r.h("4.6 Detection, Decision-Making, and Motor Control Process", 2)
    r.p("Enabled polygons are filled into one binary mask. In Lane mode the target is the midpoint of the left and right mask pixels in the near band. If only the left line is visible, the target is shifted right by 0.30 of the image width; if only the right line is visible, it is shifted left by the same amount. In Line mode the target is the median of the painted-mark pixels.")
    r.p("The normalized error is positive when the target is to the right of the camera axis. After smoothing, the PID output increases left-wheel speed and decreases right-wheel speed for a rightward correction. Forward speed is reduced as the absolute error grows. Independently, the road-pattern estimator splits the occupied mask height into near, mid, and far bands and classifies the second difference of the three band centers as STRAIGHT, LEFT CURVE, or RIGHT CURVE. If the three centers cannot be measured, the pattern is reported as unknown.")
    r.table(
        ["What the camera sees", "Decision", "Robot action"],
        [
            ["Both lane edges, target near center", "STRAIGHT, small error", "Both sides drive at similar speed"],
            ["Target to the right of the camera axis", "STEER RIGHT", "Left wheels faster than right wheels"],
            ["Target to the left of the camera axis", "STEER LEFT", "Right wheels faster than left wheels"],
            ["Only one lane edge visible", "Half-width fallback", "Keep a virtual center from the visible edge"],
            ["No usable marking in the near band", "LANE LOST", "Hold briefly, then stop or search"],
            ["Spacebar or lost UDP for 400 ms", "E-STOP / failsafe", "Motors stop"],
        ],
        "Table 11. Relationship among visual input, decision, and robot action.",
    )
    r.p("Table 11 is the SEE → DECIDE → ACT rule used in the Final demonstration. The robot does not follow a stored path. Each motor command comes from the current camera frame.")

    r.h("5. SYSTEM IMPLEMENTATION")
    r.h("5.1 Software Implementation Overview", 2)
    r.p("The Final repository contains the training notebook, the offline demo, the Control Station, and the motor firmware. robot_host.py loads models/best.onnx by default. Held-out scores for that ONNX file are in results/final/. The 50-image unseen run is in results/unseen/.")

    r.h("5.2 Input and Camera Processing", 2)
    r.p("A background thread reads the MJPEG or webcam stream and keeps only the newest frame. The vision loop crops the ROI, runs the model, computes the decision, and stops the robot if the camera stalls in Autonomous mode. A second pair of threads maintains the 20 Hz UDP heartbeat and the 1 Hz ping.")

    r.h("5.3 Visual Output", 2)
    r.p("The Control Station draws class-colored masks, class labels with confidence, the ROI, the near steering band, the camera axis, the target line, the steering hint, and the road-pattern estimate. The status bar reports camera FPS, vision FPS, inference time, latency, error, pattern, wheel commands, ping, and failsafe state.")
    r.figure(ROOT / "demonstration/left_01_annotated.jpg", 6.0)
    r.caption("Figure 6. Midterm demonstration on the team’s motorcycle footage, a road not used for training.")
    r.figure(ROOT / "results/unseen/2023-06-15_14-09-52-front_mp4_1680_jpg.rf.9373736b5c2522076d7c37daa70e9c7a_annotated.jpg", 4.8)
    r.caption("Figure 7. Final best.onnx output on a held-out test image. The system reports a near-zero error and a STRAIGHT pattern.")
    r.figure(ROOT / "results/unseen/2023-06-15_14-06-50-front_mp4_1980_jpg.rf.93ad38e16b225638bf05cc1bce309a8d_annotated.jpg", 4.8)
    r.caption("Figure 8. Final best.onnx output on a held-out test image with a rightward steering decision.")
    r.figure(ROOT / "results/unseen/2023-06-15_14-41-02-front_mp4_1500_jpg.rf.213c57d1db7b6247f1fdf93c3243bc6d_annotated.jpg", 4.8)
    r.caption("Figure 9. Failure case on a held-out test image: occlusion leaves no usable near marking, so the system reports LANE LOST.")

    r.h("5.4 Robot Integration, Motor Control, and Safety", 2)
    r.table(
        ["Signal", "Pin / packet", "Behavior"],
        [
            ["Left PWM", "G27 → ENA, 1 kHz", "Left-side speed"],
            ["Left direction", "G26 / G25 → IN1 / IN2", "Forward, reverse, or coast"],
            ["Right direction", "G14 / G13 → IN3 / IN4", "Forward, reverse, or coast"],
            ["Right PWM", "G23 → ENB, 1 kHz", "Right-side speed; blue wire on the actual robot"],
            ["Drive packet", "D,<left>,<right>", "20 Hz command; resets the failsafe timer"],
            ["Stop packet", "S", "Immediate motor stop"],
            ["Ping", "P → PONG,...", "Link check; does not reset the failsafe"],
        ],
        "Table 12. Actual controller wiring and UDP protocol.",
    )
    r.p("Table 12 repeats the live control interface. The laptop sends only high-level wheel speeds. The controller turns those speeds into direction bits and PWM. Safety does not depend on the laptop alone: if packets stop for 400 ms, the controller cuts the motors.")
    r.bullet("Spacebar or the E-STOP button zeros the motors and leaves Autonomous mode.")
    r.bullet("If no motion command arrives for 400 ms, the controller stops the motors.")
    r.bullet("If the camera stalls or inference fails in Autonomous mode, the host sends stop.")
    r.bullet("Manual drive keys work only in Manual mode.")

    r.h("6. TESTING AND EVALUATION")
    r.h("6.1 Testing Methodology", 2)
    r.p("Held-out test evaluation of the demonstrated 5-class best.onnx at imgsz 640.")
    r.bullet("Validation-split evaluation, reported separately because best.pt was selected on that split.")
    r.bullet("Synthetic checks of lane centering, fallback, line tracking, PID mixing, and road-pattern labels.")
    r.bullet("A 50-image unseen run of the demonstration ONNX model on held-out test images.")
    r.bullet("Physical Test 1 and Test 2 procedures for the robot.")

    r.h("6.2 Evaluation Metrics", 2)
    r.p("For segmentation the report uses precision, recall, F1, mAP50, and mAP50-95 for masks, plus box mAP50. The normalized confusion matrix is given in Appendix A. For the robot, the relevant measures are live camera use, a visible decision, autonomous motor commands, and safe stopping.")
    r.table(
        ["Metric", "Meaning"],
        [
            ["Precision", "Share of predicted mask pixels or instances that are correct"],
            ["Recall", "Share of true mask pixels or instances that were found"],
            ["F1", "Balance of precision and recall"],
            ["mAP50", "Mean average precision at IoU 0.50"],
            ["mAP50-95", "Mean average precision averaged from IoU 0.50 to 0.95"],
            ["Steering decision", "STRAIGHT, STEER LEFT, STEER RIGHT, or LOST from the current frame"],
        ],
        "Table 13. Evaluation metrics and what they measure.",
    )
    r.p("Table 13 separates model scores from robot behavior. A high mAP50 means the masks are accurate. The Final test still requires the robot to turn those masks into motion from live camera input.")

    r.h("6.3 Training, Validation, and Testing Results", 2)
    r.p("On the held-out test split, Ultralytics 8.4.252 validation of models/best.onnx reaches mask mAP50 0.666, mask precision 0.707, mask recall 0.644, mask mAP50-95 0.414, and box mAP50 0.738. On the validation split the same file reaches mask mAP50 0.755 and box mAP50 0.819. These scores belong to the demonstrated ONNX file.")
    r.table(
        ["Class", "Images", "Inst.", "P", "R", "F1", "Mask mAP50", "Box mAP50"],
        [
            ["divider-line", "21", "26", "0.757", "0.720", "0.738", "0.753", "0.824"],
            ["dotted-line", "96", "621", "0.823", "0.647", "0.724", "0.763", "0.901"],
            ["double-line", "3", "4", "0.348", "0.500", "0.410", "0.367", "0.510"],
            ["road-sign-line", "14", "24", "0.712", "0.625", "0.666", "0.593", "0.606"],
            ["solid-line", "105", "203", "0.894", "0.729", "0.803", "0.855", "0.849"],
            ["all classes", "112", "878", "0.707", "0.644", "0.674", "0.666", "0.738"],
        ],
        "Table 14. Test-split metrics of the demonstrated best.onnx.",
    )
    r.p("Table 14 is the held-out score of the live demonstration model. solid-line and dotted-line are the strongest driving marks. double-line is weak because the test split has only 4 instances.")
    r.table(
        ["Class", "Images", "Inst.", "P", "R", "F1", "Mask mAP50", "Box mAP50"],
        [
            ["divider-line", "37", "61", "0.622", "0.557", "0.588", "0.510", "0.631"],
            ["dotted-line", "134", "904", "0.819", "0.673", "0.739", "0.767", "0.890"],
            ["double-line", "11", "21", "0.979", "0.857", "0.914", "0.952", "0.938"],
            ["road-sign-line", "17", "33", "0.704", "0.606", "0.651", "0.667", "0.772"],
            ["solid-line", "143", "261", "0.895", "0.793", "0.841", "0.878", "0.865"],
            ["all classes", "153", "1,280", "0.804", "0.697", "0.747", "0.755", "0.819"],
        ],
        "Table 15. Validation-split metrics of the demonstrated best.onnx.",
    )
    r.p("Table 15 is reported separately because the checkpoint was selected on the validation split. double-line is strong on validation (mask mAP50 0.952) and weak on the 4-instance test subset (mask mAP50 0.367). The test score for that class should not be over-interpreted.")
    r.figure(FIG / "confusion_matrix_normalized.png", 5.4)
    r.caption("Figure 10. Normalized confusion matrix of the demonstrated best.onnx.")
    r.figure(FIG / "MaskF1_curve.png", 5.4)
    r.caption("Figure 11. Mask F1-confidence curve of the demonstrated best.onnx.")
    r.figure(ROOT / "results/final/val_batch0_pred.jpg", 4.6)
    r.caption("Figure 12. Predictions of the Final model on a held-out validation batch.")

    r.h("6.4 Sample Detection and Decision Results", 2)
    r.p("Figure 7 is a successful held-out result: both road edges and the dashed lane marks are found, the target stays near the camera axis, and the pattern estimate is STRAIGHT. Figure 8 shows a frame in which the target lies to the right, so the decision is STEER RIGHT. Figure 9 is a failure: a vehicle and glare leave no usable near marking, and the Control Station reports LANE LOST so the robot can stop or search instead of driving blind.")

    r.h("6.5 Unseen Situations", 2)
    r.p("Fifty held-out test images, never used for training or model selection, were run through the demonstration ONNX model. Detections were produced on 50 of 50 frames, with a mean of 9.3 detections per frame. The steering decision was STRAIGHT on 24 frames, STEER RIGHT on 14, STEER LEFT on 11, and LOST on 1. The road-pattern estimator returned STRAIGHT on 7 frames, LEFT CURVE on 10, RIGHT CURVE on 9, and unknown on 24. These 50 frames are not labeled for straight / left / right, so the pattern counts show coverage. Annotated frames and the decision table are stored in results/unseen/.")
    r.table(
        ["Unseen result", "Count", "Explanation"],
        [
            ["Frames with detections", "50 / 50", "The model found at least one marking on every held-out frame"],
            ["Mean detections per frame", "9.3", "Typical dashcam frames contain several dashes and edges"],
            ["STRAIGHT", "24", "Target stayed within ±0.08 of the camera axis"],
            ["STEER RIGHT", "14", "Target lay to the right of the camera axis"],
            ["STEER LEFT", "11", "Target lay to the left of the camera axis"],
            ["LOST", "1", "Near band had no usable marking, so the robot would stop or search"],
            ["Pattern STRAIGHT / LEFT / RIGHT / unknown", "7 / 10 / 9 / 24", "Pattern needs both edges through three bands; many real frames return unknown"],
        ],
        "Table 16. Fifty-image unseen run of the demonstration ONNX model.",
    )
    r.p("Table 16 shows that the Final model still produces a steering decision on unseen held-out roads. The one LOST frame is the correct safe response when the near road is blocked.")
    r.p("The eight synthetic geometry tests all passed, including centered and off-center straight lanes and left and right curves. Midterm motorcycle frames remain useful qualitative unseen scenes, but they were processed with the earlier midterm demo and are not a labeled Final robot-camera set.")
    r.table(
        ["Synthetic scenario", "Expected", "Result"],
        [
            ["Straight lane, vehicle centered", "near-zero error", "Pass"],
            ["Target shifted right", "positive error", "Pass"],
            ["Only left boundary visible", "fallback target", "Pass"],
            ["Line mode, centered stripe", "near-zero error", "Pass"],
            ["Straight mask", "STRAIGHT", "Pass"],
            ["Right-curve mask", "RIGHT CURVE", "Pass"],
            ["Left-curve mask", "LEFT CURVE", "Pass"],
            ["Positive error, PID mix", "left wheel faster", "Pass"],
        ],
        "Table 17. Decision-logic checks in src/testing/test_decision.py.",
    )
    r.p("Table 17 checks the decision code without the camera. These tests confirm that the steering math, fallback, pattern labels, and wheel mix behave as designed.")

    r.h("6.6 Autonomous Robot Testing", 2)
    r.p("The Control Station supports the two required Final missions. Test 1 uses Line mode on a Figure-8 stripe. Test 2 uses Lane mode on straight, left-curve, and right-curve courses. Robot photographs and the wiring diagram are included in this report and in demonstration/. Video links still need to be pasted in demonstration/README.md after upload.")
    r.table(
        ["Test", "Mode", "Required evidence", "Status in Version 2"],
        [
            ["Test 1 Figure-8", "Line", "Video of autonomous tracking through both loops", "Video link still to be added"],
            ["Test 2A straight lane", "Lane", "Video of centering without manual steering", "Video link still to be added"],
            ["Test 2B left and right curves", "Lane", "Video of curve response and pattern display", "Video link still to be added"],
            ["Failsafe / E-STOP", "either", "Stop on Spacebar and on lost UDP or camera", "Implemented in host and firmware"],
            ["Robot photographs", "—", "Front, side, camera mount, electronics", "Included in demonstration/pictures/"],
            ["Wiring diagram", "—", "Actual controller, driver, motors, and power", "Included as Figure 5 and Table 3"],
        ],
        "Table 18. Final robot test plan and Version 2 evidence.",
    )
    r.p("Table 18 lists what the Final demonstration must show. Photographs and wiring are now in the repository. The remaining submission item is the public video links.")
    r.figure(ROOT / "demonstration/pictures/robot_rear.jpg", 4.4)
    r.caption("Figure 13. Rear / top view of the completed robot, battery pack, and phone mount.")

    r.h("7. RESULTS AND DISCUSSION")
    r.h("7.1 Computer Vision and System Performance", 2)
    r.p("The demonstrated 5-class ONNX keeps usable accuracy on the main driving marks: solid-line mask mAP50 0.855 and dotted-line 0.763 on the test split. The confusion matrix and curves for this file are stored in results/final/. The 50-image unseen run produced a steering decision on 49 frames and a safe LOST decision on 1 frame.")

    r.h("7.2 Analysis of Results", 2)
    r.p("The classes with the most training data remain the most reliable. The Control Station can center between the left and right detected marks, and it uses a half-width fallback when only one side is visible. The demonstrated model does not add a separate drivable-area class.")
    r.p("Mask mAP50-95 remains lower than box mAP50 because lane marks are only a few pixels wide. dotted-line also contributes many background false positives at low confidence, which is why the live threshold stays at 0.35 and can be raised if indoor glare produces extra dashes. The road-pattern estimator is reliable on clean synthetic masks and only partly available on real frames: 24 of 50 unseen images still returned unknown because both boundaries could not be tracked through all three bands.")

    r.h("7.3 Midterm Failure Cases and Final Mitigations", 2)
    r.bullet("Missing lane center when one boundary left the frame: single-boundary half-width fallback.")
    r.bullet("Domain gap between dashcam training images and a low camera: 200 motorcycle frames and 34 phone photos added to training; ROI sliders in the Control Station.")
    r.bullet("CPU speed: ONNX export of the demonstration model, with an optional 320 export for faster control.")
    r.bullet("Dashed-line dropouts and wireless risk: 0.40 s hold, search or stop, 20 Hz heartbeat, E-STOP, and 400 ms controller cutoff.")

    r.h("8. PROBLEMS ENCOUNTERED AND LIMITATIONS")
    r.p("The demonstrated weights are the 5-class models/best.onnx and the paired models/best.pt. The training folder still contains lane and line labels, which this checkpoint does not predict.")
    r.bullet("double-line still has only 133 instances and 4 test instances.")
    r.bullet("The demonstrated model cannot use the lane and line training labels because they are not among its five outputs.")
    r.bullet("The road-pattern estimate still returns unknown on many real frames.")
    r.p("The main hardware downside is the offloaded architecture. The laptop runs the camera processing and decision logic, so the Android IP camera and the onboard controller must stay connected to the same wireless network. Both devices support 2.4 GHz only, which rules out a 5 GHz link. The team used a COMFAST CF-E314N as the access point, but the connection still struggled. In a crowded or noisy 2.4 GHz environment the stream can lag, drop frames, or interrupt UDP motor commands. The 400 ms failsafe stops the robot when commands cease, but it cannot restore a lost camera or control link.")
    r.bullet("Demonstration videos still need public links in demonstration/README.md.")
    r.bullet("Wi-Fi credentials were removed from the published firmware and must be placed in a local wifi_secrets.h file.")

    r.h("9. CONCLUSION AND RECOMMENDATIONS")
    r.h("9.1 Conclusion", 2)
    r.p("Team Jadiktus closed the loop from the lane segmenter to a 4WD control stack. The demonstration model is the 5-class best.onnx. On the held-out test split that file reaches mask mAP50 0.666 and box mAP50 0.738. The Control Station converts live masks into a steering error, a road-pattern estimate, and UDP motor commands, with E-STOP and a 400 ms hardware failsafe. Version 2 documents the completed robot, the actual wiring, and the unseen evaluation. The offloaded laptop design works only while the 2.4 GHz link among the phone, laptop, and controller remains stable.")

    r.h("9.2 Recommendations", 2)
    r.bullet("Collect and label at least 50 robot-camera frames from the Final tracks, including double-line and indoor tape if those marks are used.")
    r.bullet("Add more double-line examples so every required class exceeds 150 samples.")
    r.bullet("Raise the live confidence threshold on high-glare floors if dotted-line false positives appear.")
    r.bullet("Upload Test 1 and Test 2 videos and paste the links in demonstration/README.md.")
    r.bullet("If the laptop CPU is too slow at 640, export a 320 ONNX or OpenVINO model and re-check steering delay.")
    r.bullet("Keep the COMFAST CF-E314N close to the robot, reduce other 2.4 GHz traffic during testing, and consider onboard inference later so the robot no longer depends on a live Wi-Fi camera and command link.")

    r.h("REFERENCES")
    refs = [
        "bestgetsbetter. (2023). JPJ [Data set]. Roboflow Universe. https://universe.roboflow.com/bestgetsbetter/jpj",
        "Bolya, D., Zhou, C., Xiao, F., & Lee, Y. J. (2019). YOLACT: Real-time instance segmentation. Proceedings of the IEEE/CVF International Conference on Computer Vision, 9157–9166.",
        "Bradski, G. (2000). The OpenCV library. Dr. Dobb’s Journal of Software Tools, 25(11), 120–123.",
        "DataCluster Labs. (2023). Lane detection / road line detection image dataset [Data set]. Kaggle. https://www.kaggle.com/datasets/dataclusterlabs/lane-detection-road-line-detection-image-dataset",
        "Espressif Systems. (2024). Arduino core for the ESP32 [Computer software]. https://github.com/espressif/arduino-esp32",
        "Harris, C. R., et al. (2020). Array programming with NumPy. Nature, 585, 357–362.",
        "Jocher, G., Qiu, J., & Chaurasia, A. (2023). Ultralytics YOLO [Computer software]. https://github.com/ultralytics/ultralytics",
        "Lin, T.-Y., et al. (2014). Microsoft COCO: Common objects in context. ECCV 2014, 740–755.",
        "Paszke, A., et al. (2019). PyTorch: An imperative style, high-performance deep learning library. NeurIPS, 32.",
        "Redmon, J., Divvala, S., Girshick, R., & Farhadi, A. (2016). You only look once: Unified, real-time object detection. CVPR, 779–788.",
        "sadhliroomyprime. (2023). Motorcycle night ride semantic segmentation [Data set]. Kaggle. https://www.kaggle.com/datasets/sadhliroomyprime/motorcycle-night-ride-semantic-segmentation",
        "sovitrath. (n.d.). Road lane instance segmentation [Data set]. Kaggle. https://www.kaggle.com/datasets/sovitrath/road-lane-instance-segmentation",
    ]
    for ref in refs:
        para = r.doc.add_paragraph()
        para.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        para.paragraph_format.left_indent = Cm(1.0)
        para.paragraph_format.first_line_indent = Cm(-1.0)
        para.paragraph_format.space_after = Pt(4)
        run = para.add_run(ref)
        set_run_font(run, size=12)

    r.h("APPENDICES")
    r.h("Appendix A. Confusion Matrix and Curves", 2)
    r.figure(FIG / "confusion_matrix.png", 5.4)
    r.caption("Figure A1. Confusion matrix of the demonstrated best.onnx.")
    r.figure(FIG / "MaskPR_curve.png", 5.4)
    r.caption("Figure A2. Mask precision-recall curve of the demonstrated best.onnx.")
    r.figure(FIG / "midterm_results.png", 5.6)
    r.caption("Figure A3. Midterm training curves retained for comparison.")

    r.h("Appendix B. Final Model and Robot Summary", 2)
    r.table(
        ["Item", "Value"],
        [
            ["Architecture", "YOLOv8n-seg, 5-class demo ONNX, 640×640"],
            ["Classes", "divider-line, dotted-line, double-line, road-sign-line, solid-line"],
            ["Demo weights", "models/best.onnx, 640×640"],
            ["Training weights", "models/best.pt"],
            ["Test mask / box mAP50", "0.666 / 0.738"],
            ["Control", "PID Kp 0.80, Kd 0.05, UDP 20 Hz"],
            ["Safety", "Spacebar E-STOP and 400 ms controller watchdog"],
            ["Actual ENB wire", "L298N ENB to ESP32 G23"],
            ["Power", "2× 18650, 7.4–8.4 V, switch, L298N 5V to ESP32 V5"],
        ],
        "Table B1. Consolidated Final system specification.",
    )
    r.p("Table B1 is the one-page summary of the submitted system. The ENB connection is the actual blue wire from the L298N to G23.")

    r.h("Appendix C. Commands", 2)
    for cmd in [
        "python robot_host.py",
        "python robot_host.py --bench models/best.onnx --imgsz 640",
        "python src/testing/evaluate_model.py --model models/best.onnx",
        "python src/testing/run_unseen.py --model models/best.onnx --limit 50",
        "python src/testing/test_decision.py",
    ]:
        r.p(cmd, align="left", first_line=False, space_after=2)

    r.h("Appendix D. Repository Structure", 2)
    r.p("README.md, requirements.txt, robot_host.py, src/vision, src/training, src/testing, src/robot, dataset/, lane_yolo/, models/, results/, demonstration/ including demonstration/pictures/ and the wiring diagram, report/, and esp32_robot/.")
    r.table(
        ["Material", "Location"],
        [
            ["Final report Version 2", "report/Jadiktus_Final_Project_Report_v2.docx"],
            ["Source code", "src/, robot_host.py, esp32_robot/"],
            ["Dataset", "dataset/README.md, lane_yolo/"],
            ["Trained model", "models/best.onnx, models/best.pt"],
            ["Results", "results/final/, results/unseen/"],
            ["Robot photographs", "demonstration/pictures/"],
            ["Wiring diagram", "demonstration/wiring_diagram_team.png"],
        ],
        "Table D1. Required Final submission materials and their GitHub locations.",
    )
    r.p("Table D1 is the checklist for the GitHub submission. Each required material has a fixed path so the instructor can open it from the repository README.")

    r.save()


if __name__ == "__main__":
    build()

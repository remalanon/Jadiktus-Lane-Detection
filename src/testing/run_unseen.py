#!/usr/bin/env python3
"""Run the demo ONNX model on held-out test images and save annotated SEE-DECIDE outputs."""
import argparse
import csv
import sys
from pathlib import Path

import cv2

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from robot_host import PALETTE, Vision, analyze, extract  # noqa: E402


def draw(frame, dets, res, names, enabled):
    vis = frame.copy()
    layer = vis.copy()
    for c, s, poly in dets:
        if c not in enabled or len(poly) < 3:
            continue
        col = PALETTE[c % len(PALETTE)]
        cv2.fillPoly(layer, [poly], col)
        cv2.polylines(vis, [poly], True, col, 2)
        x, y = poly[poly[:, 1].argmin()]
        cv2.putText(vis, f"{names.get(c, c)} {s:.2f}", (int(x) + 3, max(14, int(y) - 3)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, col, 1, cv2.LINE_AA)
    vis = cv2.addWeighted(layer, 0.40, vis, 0.60, 0)
    h, w = vis.shape[:2]
    yb = int(h * 0.65)
    cv2.line(vis, (w // 2, yb), (w // 2, h - 1), (255, 255, 255), 1)
    if res is not None:
        cx = int(res["cx"])
        cv2.line(vis, (cx, yb), (cx, h - 1), (0, 255, 0), 2)
        cv2.circle(vis, (cx, (yb + h) // 2), 6, (0, 255, 0), -1)
        err = res["err"]
        hint = "STRAIGHT" if abs(err) < 0.08 else ("STEER RIGHT" if err > 0 else "STEER LEFT")
        cv2.putText(vis, f"err {err:+.2f} {hint} | {res.get('pattern', 'unknown')}",
                    (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
    else:
        cv2.putText(vis, "LANE LOST", (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
    return vis


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=str(ROOT / "models" / "best.onnx"))
    ap.add_argument("--source", default=str(ROOT / "lane_yolo" / "images" / "test"))
    ap.add_argument("--out", default=str(ROOT / "results" / "unseen"))
    ap.add_argument("--limit", type=int, default=50)
    ap.add_argument("--conf", type=float, default=0.35)
    args = ap.parse_args()

    src = Path(args.source)
    files = sorted(p for p in src.iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png"})
    files = files[: args.limit]
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    vision = Vision()
    vision.load(args.model)
    enabled = set(vision.names)
    rows = []
    for path in files:
        frame = cv2.imread(str(path))
        if frame is None:
            continue
        result = vision.infer(frame, args.conf, 640)
        dets = extract(result)
        res = analyze(dets, frame.shape, enabled, band=0.35, mode="lane", lane_half_width=0.30)
        vis = draw(frame, dets, res, vision.names, enabled)
        dest = out / f"{path.stem}_annotated.jpg"
        cv2.imwrite(str(dest), vis)
        counts = {}
        for c, _s, _p in dets:
            counts[vision.names.get(c, str(c))] = counts.get(vision.names.get(c, str(c)), 0) + 1
        rows.append({
            "file": path.name,
            "detections": sum(counts.values()),
            "classes": "; ".join(f"{k}:{v}" for k, v in counts.items()),
            "err": "" if res is None else f"{res['err']:+.3f}",
            "pattern": "unknown" if res is None else res.get("pattern", "unknown"),
            "decision": "LOST" if res is None else (
                "STRAIGHT" if abs(res["err"]) < 0.08 else ("STEER RIGHT" if res["err"] > 0 else "STEER LEFT")
            ),
        })
        print(path.name, rows[-1]["decision"], rows[-1]["pattern"], rows[-1]["classes"])

    csv_path = out / "unseen_results.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()) if rows else
                                ["file", "detections", "classes", "err", "pattern", "decision"])
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {len(rows)} annotated frames to {out}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Evaluate the demonstrated Final model on the held-out test and validation splits."""
import argparse
import json
from pathlib import Path

from ultralytics import YOLO

ROOT = Path(__file__).resolve().parents[2]


def summarize(metrics):
    names = metrics.names
    rows = []
    for i, name in names.items():
        if i >= len(metrics.seg.p):
            continue
        p = float(metrics.seg.p[i])
        r = float(metrics.seg.r[i])
        f1 = 0.0 if (p + r) == 0 else 2 * p * r / (p + r)
        rows.append({
            "class": name,
            "images": int(metrics.nt_per_image[i]) if metrics.nt_per_image is not None else None,
            "instances": int(metrics.nt_per_class[i]) if metrics.nt_per_class is not None else None,
            "mask_p": p,
            "mask_r": r,
            "mask_f1": f1,
            "mask_map50": float(metrics.seg.ap50[i]),
            "mask_map50_95": float(metrics.seg.ap[i]),
            "box_map50": float(metrics.box.ap50[i]),
        })
    return {
        "results_dict": {k: float(v) for k, v in metrics.results_dict.items()},
        "speed_ms": {k: float(v) for k, v in metrics.speed.items()},
        "per_class": rows,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=str(ROOT / "models" / "best.onnx"))
    ap.add_argument("--data", default=str(ROOT / "lane_yolo" / "data.yaml"))
    ap.add_argument("--imgsz", type=int, default=640)
    ap.add_argument("--out", default=str(ROOT / "results" / "final"))
    args = ap.parse_args()

    model = YOLO(args.model, task="segment")
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    report = {
        "model": args.model,
        "task": "segment",
        "imgsz": args.imgsz,
        "classes": list(model.names.values()) if isinstance(model.names, dict) else list(model.names),
    }
    for split in ("test", "val"):
        metrics = model.val(
            data=args.data, split=split, imgsz=args.imgsz, plots=True,
            project=str(out), name=f"{split}_eval", exist_ok=True,
        )
        report[split] = summarize(metrics)

    dest = out / "metrics.json"
    dest.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("wrote", dest)


if __name__ == "__main__":
    main()

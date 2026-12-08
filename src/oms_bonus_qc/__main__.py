"""CLI entrypoint for Day 22 Bonus QC & IAA toolkit.

Usage:
  python -m src.oms_bonus_qc check --input work/after --out reports/x_after --config config/lab.yaml --manifest qc/pack_manifest.jsonl --images-dir data/images
  python -m src.oms_bonus_qc iaa --oms-p1 exports/before/oms.xml --oms-p2 path/to/oms_binh.xml --pose-p1 exports/before/pose.xml --pose-p2 path/to/pose_binh.xml --config config/lab.yaml --manifest qc/pack_manifest.jsonl --out reports/iaa.json
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import yaml

from src.oms_bonus_qc.checker import run_extended_checks, write_extended_report
from src.oms_bonus_qc.iaa import compare_oms_passes, compare_pose_passes


def _load_cfg(config_path: Path) -> tuple[dict, dict]:
    cfg = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    lab_root = config_path.resolve().parent.parent if config_path.parent.name == "config" else config_path.resolve().parent
    seat_map = json.loads((lab_root / cfg["seat_map"]).read_text(encoding="utf-8"))
    thresholds = yaml.safe_load((lab_root / cfg["thresholds"]).read_text(encoding="utf-8"))
    return seat_map, thresholds


def cmd_check(args: argparse.Namespace) -> int:
    seat_map, _ = _load_cfg(Path(args.config))
    res = run_extended_checks(
        Path(args.input),
        seat_map,
        manifest_path=Path(args.manifest) if args.manifest else None,
        images_dir=Path(args.images_dir) if args.images_dir else None,
        luma_threshold=float(args.luma_threshold),
    )
    write_extended_report(res, Path(args.out))
    print(json.dumps(res["summary"], ensure_ascii=False))
    return 0


def cmd_iaa(args: argparse.Namespace) -> int:
    _, thresholds = _load_cfg(Path(args.config))
    manifest_path = Path(args.manifest) if args.manifest else None
    payload: dict = {}
    if args.oms_p1 and args.oms_p2:
        payload["oms"] = compare_oms_passes(Path(args.oms_p1), Path(args.oms_p2), manifest_path=manifest_path)
    if args.pose_p1 and args.pose_p2:
        payload["pose"] = compare_pose_passes(Path(args.pose_p1), Path(args.pose_p2), thresholds, manifest_path=manifest_path)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({
        "oms_matched": payload.get("oms", {}).get("total_matched"),
        "oms_mean_iou": payload.get("oms", {}).get("mean_iou"),
        "pose_paired": payload.get("pose", {}).get("n_paired_skeletons"),
        "pose_state_acc": payload.get("pose", {}).get("overall_state_accuracy"),
        "pose_vis_pck_5px": payload.get("pose", {}).get("overall_visible_pck_5px"),
    }, ensure_ascii=False))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="oms_bonus_qc")
    sub = parser.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("check", help="run extended X_* cross-checks on a normalized work directory")
    c.add_argument("--input", required=True)
    c.add_argument("--out", required=True)
    c.add_argument("--config", default="config/lab.yaml")
    c.add_argument("--manifest", default="")
    c.add_argument("--images-dir", default="")
    c.add_argument("--luma-threshold", type=float, default=10.0)
    c.set_defaults(func=cmd_check)

    iaa = sub.add_parser("iaa", help="compute OMS & Pose IAA between Pass 1 and Pass 2 XMLs")
    iaa.add_argument("--oms-p1", default="")
    iaa.add_argument("--oms-p2", default="")
    iaa.add_argument("--pose-p1", default="")
    iaa.add_argument("--pose-p2", default="")
    iaa.add_argument("--config", default="config/lab.yaml")
    iaa.add_argument("--manifest", default="")
    iaa.add_argument("--out", required=True)
    iaa.set_defaults(func=cmd_iaa)

    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())

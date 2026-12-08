"""Read-only extended OMS + Pose cross-checker (X_* rules) for Day 22 OMS lab.

Rules complement (never duplicate) oms_lab.qc starter checks:
  - X_SEAT_BAND_MISMATCH  : Box horizontal center disagrees with zoe_rear seat band (outside ambiguity margin).
  - X_POSE_NO_PERSON_BOX  : Skeleton seat has no matching person box on the same image.
  - X_POSE_DUP_SEAT       : More skeletons on a (image, seat) than person boxes on that (image, seat).
  - X_POSE_OUTSIDE_BOX    : Skeleton visible/occluded keypoints fall mostly outside its matched person box.
  - X_POSE_MISSING        : A person box on a pose_required image has no skeleton (prompts OUT_OF_SCOPE check).
  - X_POSE_LR_ANATOMY     : Systemic image-left/right swap (even=right vs odd=left) on torso/face pairs.
  - X_AGE_CHILD_NO_SEAT   : Box labeled age=child without a child_seat on the same seat and tall adult-like height.
  - X_DARK_REGION_REVIEW  : Low-luminance rear-bench region (< threshold) requiring gamma-boosted visual review.
"""

from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from oms_lab.normalize import load_manifest_by_name, read_jsonl

# Core symmetric pairs (image-right even ID, image-left odd ID) less prone to deliberate arm crossing
CORE_LR_PAIRS: tuple[tuple[int, int, str], ...] = (
    (2, 3, "eyes"),
    (4, 5, "ears"),
    (6, 7, "shoulders"),
    (12, 13, "hips"),
)


def _x_issue(
    rule_id: str,
    severity: str,
    image_uid: str,
    file_name: str,
    annotation_uids: list[str],
    description: str,
    **extra: Any,
) -> dict[str, Any]:
    row: dict[str, Any] = {
        "rule_id": rule_id,
        "severity": severity,
        "image_uid": image_uid,
        "file_name": file_name,
        "annotation_uids": annotation_uids,
        "description": description,
    }
    row.update(extra)
    return row


def _expected_band_seat(cx_frac: float, seat_map: dict[str, Any]) -> tuple[str | None, bool]:
    """Return (seat_id, is_ambiguous) from seat_map bands_x_fraction and ambiguous_band_half_width."""
    bands = seat_map.get("bands_x_fraction") or {}
    margin = float(seat_map.get("ambiguous_band_half_width", 0.04))
    matched = None
    for seat, bounds in bands.items():
        lo, hi = float(bounds[0]), float(bounds[1])
        if lo <= cx_frac <= hi:
            matched = seat
            break
    # Check if cx_frac sits within ambiguity margin of any internal band boundary
    boundaries = sorted({float(b[0]) for b in bands.values()} | {float(b[1]) for b in bands.values()})
    internal = [b for b in boundaries if 0.0 < b < 1.0]
    ambiguous = any(abs(cx_frac - b) <= margin for b in internal)
    return matched, ambiguous


def check_seat_bands(
    boxes: list[dict[str, Any]],
    images: dict[str, dict[str, Any]],
    seat_map: dict[str, Any],
) -> list[dict[str, Any]]:
    issues: list[dict[str, Any]] = []
    allowed = {s for s, st in (seat_map.get("seats") or {}).items() if st != "not_present"}
    for box in boxes:
        seat = box.get("seat")
        if seat not in allowed:
            continue
        img = images.get(box["image_uid"])
        if not img or not img.get("width"):
            continue
        x1, _y1, x2, _y2 = box["bbox"]
        cx_frac = 0.5 * (float(x1) + float(x2)) / float(img["width"])
        expected, ambiguous = _expected_band_seat(cx_frac, seat_map)
        if expected and not ambiguous and expected != seat:
            issues.append(_x_issue(
                "X_SEAT_BAND_MISMATCH",
                "REVIEW",
                box["image_uid"],
                img["file_name"],
                [box["annotation_uid"]],
                f"{box['label']} labeled seat={seat} but horizontal center {cx_frac:.3f} falls clearly in {expected} band",
                seat=seat,
                expected_seat=expected,
                cx_frac=round(cx_frac, 4),
            ))
    return issues


def check_age_size_consistency(
    boxes: list[dict[str, Any]],
    images: dict[str, dict[str, Any]],
    tall_ratio: float = 0.65,
) -> list[dict[str, Any]]:
    issues: list[dict[str, Any]] = []
    child_seat_keys = {(b["image_uid"], b.get("seat")) for b in boxes if b.get("label") == "child_seat"}
    for box in boxes:
        if box.get("label") != "person" or box.get("age") != "child":
            continue
        img = images.get(box["image_uid"])
        if not img or not img.get("height"):
            continue
        _x1, y1, _x2, y2 = box["bbox"]
        h_ratio = (float(y2) - float(y1)) / float(img["height"])
        has_cs = (box["image_uid"], box.get("seat")) in child_seat_keys
        if not has_cs and h_ratio >= tall_ratio:
            issues.append(_x_issue(
                "X_AGE_CHILD_NO_SEAT",
                "REVIEW",
                box["image_uid"],
                img["file_name"],
                [box["annotation_uid"]],
                f"person at {box.get('seat')} labeled age=child without child_seat and height ratio {h_ratio:.2f} >= {tall_ratio:.2f}",
                seat=box.get("seat"),
                height_ratio=round(h_ratio, 3),
            ))
    return issues


def check_pose_oms_alignment(
    boxes: list[dict[str, Any]],
    poses: list[dict[str, Any]],
    images: dict[str, dict[str, Any]],
    manifest_by_name: dict[str, dict[str, Any]] | None = None,
    box_pad_px: float = 15.0,
) -> list[dict[str, Any]]:
    issues: list[dict[str, Any]] = []
    persons_by_key: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    persons_by_img: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for b in boxes:
        if b.get("label") == "person":
            persons_by_key[(b["image_uid"], b.get("seat") or "")].append(b)
            persons_by_img[b["image_uid"]].append(b)

    poses_by_key: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for sk in poses:
        key = (sk["image_uid"], sk.get("seat") or "")
        poses_by_key[key].append(sk)
        img = images.get(sk["image_uid"], {"file_name": ""})
        fn = img.get("file_name", "")

        matched_persons = persons_by_key.get(key, [])
        if not matched_persons:
            issues.append(_x_issue(
                "X_POSE_NO_PERSON_BOX",
                "ERROR",
                sk["image_uid"],
                fn,
                [sk["annotation_uid"]],
                f"skeleton seat={sk.get('seat')} has no matching person box on the same image/seat",
                seat=sk.get("seat"),
            ))
            continue

        # Check fraction of non-outside keypoints falling inside any matched person box (with padding)
        obs_pts = [
            pt for pt in sk.get("points", [])
            if pt.get("state") != "outside" and pt.get("x") is not None and pt.get("y") is not None
        ]
        if obs_pts:
            best_inside = 0.0
            for pb in matched_persons:
                x1, y1, x2, y2 = pb["bbox"]
                inside = sum(
                    1 for pt in obs_pts
                    if (x1 - box_pad_px) <= float(pt["x"]) <= (x2 + box_pad_px)
                    and (y1 - box_pad_px) <= float(pt["y"]) <= (y2 + box_pad_px)
                )
                best_inside = max(best_inside, inside / len(obs_pts))
            if best_inside < 0.5:
                issues.append(_x_issue(
                    "X_POSE_OUTSIDE_BOX",
                    "REVIEW",
                    sk["image_uid"],
                    fn,
                    [sk["annotation_uid"]],
                    f"only {best_inside:.0%} of skeleton keypoints lie inside person box at seat={sk.get('seat')} (likely wrong seat attribute or misaligned skeleton)",
                    seat=sk.get("seat"),
                    inside_fraction=round(best_inside, 3),
                ))

    for (image_uid, seat), sk_list in poses_by_key.items():
        n_persons = len(persons_by_key.get((image_uid, seat), []))
        if n_persons > 0 and len(sk_list) > n_persons:
            fn = images.get(image_uid, {}).get("file_name", "")
            issues.append(_x_issue(
                "X_POSE_DUP_SEAT",
                "REVIEW",
                image_uid,
                fn,
                [sk["annotation_uid"] for sk in sk_list],
                f"{len(sk_list)} skeletons share seat={seat} while OMS has only {n_persons} person box(es)",
                seat=seat,
            ))

    # Check missing pose on pose_required images
    if manifest_by_name:
        for image_uid, img in images.items():
            fn = img.get("file_name", "")
            m_row = manifest_by_name.get(fn)
            if not m_row or m_row.get("pose_required") is not True:
                continue
            for pb in persons_by_img.get(image_uid, []):
                key = (image_uid, pb.get("seat") or "")
                if not poses_by_key.get(key):
                    issues.append(_x_issue(
                        "X_POSE_MISSING",
                        "REVIEW",
                        image_uid,
                        fn,
                        [pb["annotation_uid"]],
                        f"person at seat={pb.get('seat')} on pose_required image has no skeleton (confirm OUT_OF_SCOPE or add pose)",
                        seat=pb.get("seat"),
                    ))
    return issues


def check_pose_lr_anatomy(
    poses: list[dict[str, Any]],
    images: dict[str, dict[str, Any]],
    min_pair_dx_px: float = 12.0,
) -> list[dict[str, Any]]:
    """Flag systemic image-L/R swap when >= 2 core symmetric pairs have even.x < odd.x."""
    issues: list[dict[str, Any]] = []
    for sk in poses:
        by_id = {pt["id"]: pt for pt in sk.get("points", [])}
        swapped = []
        checked = 0
        for r_id, l_id, name in CORE_LR_PAIRS:
            pr, pl = by_id.get(r_id), by_id.get(l_id)
            if not pr or not pl:
                continue
            if pr.get("state") == "outside" or pl.get("state") == "outside":
                continue
            if pr.get("x") is None or pl.get("x") is None:
                continue
            checked += 1
            if float(pr["x"]) < float(pl["x"]) - min_pair_dx_px:
                swapped.append(f"{name}({r_id}<{l_id})")
        if len(swapped) >= 2:
            fn = images.get(sk["image_uid"], {}).get("file_name", "")
            issues.append(_x_issue(
                "X_POSE_LR_ANATOMY",
                "REVIEW",
                sk["image_uid"],
                fn,
                [sk["annotation_uid"]],
                f"systemic image-L/R inversion on {len(swapped)}/{checked} core pairs: {', '.join(swapped)}",
                seat=sk.get("seat"),
                swapped_pairs=swapped,
            ))
    return issues


def check_dark_regions(
    images: dict[str, dict[str, Any]],
    images_dir: Path,
    seat_map: dict[str, Any],
    luma_threshold: float = 10.0,
) -> list[dict[str, Any]]:
    """Flag dark S3/S5 rear-bench regions where hidden child_seat/person/belt need gamma review."""
    issues: list[dict[str, Any]] = []
    bands = seat_map.get("bands_x_fraction") or {}
    for image_uid, img in sorted(images.items(), key=lambda kv: kv[1].get("file_name", "")):
        fn = img.get("file_name", "")
        img_path = images_dir / fn
        if not img_path.is_file():
            continue
        arr = np.asarray(Image.open(img_path).convert("L"), dtype=np.float32)
        h, w = arr.shape
        y0, y1 = int(0.45 * h), int(0.95 * h)
        for seat in ("S3", "S5"):
            if seat not in bands:
                continue
            lo, hi = float(bands[seat][0]), float(bands[seat][1])
            x0, x1 = int(lo * w), int(hi * w)
            patch = arr[y0:y1, x0:x1]
            mean_luma = float(patch.mean()) if patch.size else 255.0
            p90_luma = float(np.percentile(patch, 90)) if patch.size else 255.0
            if mean_luma < luma_threshold:
                issues.append(_x_issue(
                    "X_DARK_REGION_REVIEW",
                    "REVIEW",
                    image_uid,
                    fn,
                    [],
                    f"dark rear-bench region {seat} (mean_luma={mean_luma:.1f}, p90={p90_luma:.1f} < {luma_threshold:.0f}); inspect with gamma boost",
                    seat=seat,
                    mean_luma=round(mean_luma, 2),
                    p90_luma=round(p90_luma, 2),
                ))
    return issues


def run_extended_checks(
    work_dir: Path,
    seat_map: dict[str, Any],
    *,
    manifest_path: Path | None = None,
    images_dir: Path | None = None,
    luma_threshold: float = 10.0,
) -> dict[str, Any]:
    images = {row["image_uid"]: row for row in read_jsonl(work_dir / "images.jsonl")}
    boxes = read_jsonl(work_dir / "boxes.jsonl")
    poses = read_jsonl(work_dir / "poses.jsonl")
    manifest_by_name = load_manifest_by_name(manifest_path) if manifest_path else {}

    issues: list[dict[str, Any]] = []
    issues.extend(check_seat_bands(boxes, images, seat_map))
    issues.extend(check_age_size_consistency(boxes, images))
    issues.extend(check_pose_oms_alignment(boxes, poses, images, manifest_by_name))
    issues.extend(check_pose_lr_anatomy(poses, images))
    if images_dir is not None:
        issues.extend(check_dark_regions(images, images_dir, seat_map, luma_threshold=luma_threshold))

    by_rule: dict[str, int] = defaultdict(int)
    for iss in issues:
        by_rule[iss["rule_id"]] += 1

    summary = {
        "n_images": len(images),
        "n_boxes": len(boxes),
        "n_poses": len(poses),
        "n_total": len(issues),
        "n_error": sum(1 for i in issues if i["severity"] == "ERROR"),
        "n_review": sum(1 for i in issues if i["severity"] == "REVIEW"),
        "by_rule": dict(sorted(by_rule.items())),
    }
    return {"summary": summary, "issues": issues}


def write_extended_report(result: dict[str, Any], out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "summary.json").write_text(json.dumps(result["summary"], indent=2, ensure_ascii=False), encoding="utf-8")
    (out_dir / "issues.json").write_text(json.dumps(result["issues"], indent=2, ensure_ascii=False), encoding="utf-8")
    with (out_dir / "issues.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(("rule_id", "severity", "file_name", "seat", "annotation_uids", "description"))
        for row in result["issues"]:
            writer.writerow((
                row["rule_id"],
                row["severity"],
                row["file_name"],
                row.get("seat", ""),
                "|".join(row.get("annotation_uids") or []),
                row["description"],
            ))

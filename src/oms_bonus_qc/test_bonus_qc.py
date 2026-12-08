"""Unit tests for Day 22 Bonus QC & IAA toolkit (src/oms_bonus_qc)."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import yaml
from PIL import Image

from oms_lab.xmlio import write_images_xml
from src.oms_bonus_qc.__main__ import main
from src.oms_bonus_qc.checker import (
    check_age_size_consistency,
    check_dark_regions,
    check_pose_lr_anatomy,
    check_pose_oms_alignment,
    check_seat_bands,
)
from src.oms_bonus_qc.iaa import compare_oms_passes, compare_pose_passes

ROOT = Path(__file__).resolve().parents[2]
SEAT = json.loads((ROOT / "config/seat_maps/zoe_rear.json").read_text(encoding="utf-8"))
THR = yaml.safe_load((ROOT / "config/thresholds.yaml").read_text(encoding="utf-8"))
IMGS = {"i1": {"image_uid": "i1", "file_name": "d22_wa01.jpg", "width": 960, "height": 640}}


def _box(uid="b1", label="person", seat="S3", bbox=None, age="adult", belt="not_fastened", can_review=False, occluded=False):
    row = {
        "image_uid": "i1",
        "annotation_uid": uid,
        "label": label,
        "seat": seat,
        "bbox": bbox or [50.0, 100.0, 300.0, 600.0],
        "occluded": occluded,
    }
    if label == "person":
        row.update({"age": age, "belt": belt, "can_review": can_review})
    return row


def _skeleton(uid="p1", seat="S3", cx=200.0, cy=350.0, swapped_lr=False):
    # Even IDs = image-right (cx + dx), odd IDs = image-left (cx - dx)
    sign = -1.0 if swapped_lr else 1.0
    coords = {
        1: (cx, cy - 120),
        2: (cx + 15 * sign, cy - 135), 3: (cx - 15 * sign, cy - 135),
        4: (cx + 35 * sign, cy - 130), 5: (cx - 35 * sign, cy - 130),
        6: (cx + 60 * sign, cy - 60),  7: (cx - 60 * sign, cy - 60),
        8: (cx + 75 * sign, cy),       9: (cx - 75 * sign, cy),
        10: (cx + 70 * sign, cy + 60), 11: (cx - 70 * sign, cy + 60),
        12: (cx + 45 * sign, cy + 60), 13: (cx - 45 * sign, cy + 60),
        14: (cx + 50 * sign, cy + 150), 15: (cx - 50 * sign, cy + 150),
        16: (cx + 50 * sign, cy + 230), 17: (cx - 50 * sign, cy + 230),
    }
    points = [{"id": pid, "state": "visible", "x": x, "y": y} for pid, (x, y) in coords.items()]
    return {"image_uid": "i1", "annotation_uid": uid, "label": "person", "seat": seat, "points": points}


def test_seat_band_mismatch_catches_wrong_side_and_ignores_boundary_margin():
    # Box on right side (cx=728/960=0.758) mistakenly labeled S3 -> flagged
    bad = _box(seat="S3", bbox=[508.0, 50.0, 948.0, 640.0])
    issues = check_seat_bands([bad], IMGS, SEAT)
    assert [i["rule_id"] for i in issues] == ["X_SEAT_BAND_MISMATCH"]
    assert issues[0]["expected_seat"] == "S5"

    # Box near S3/S4 boundary (cx=0.34, within +-0.04 of 0.35) labeled S4 -> quiet (ambiguous margin)
    borderline = _box(seat="S4", bbox=[226.4, 100.0, 426.4, 600.0])
    assert check_seat_bands([borderline], IMGS, SEAT) == []

    # Valid S5 box -> quiet
    good = _box(seat="S5", bbox=[508.0, 50.0, 948.0, 640.0])
    assert check_seat_bands([good], IMGS, SEAT) == []


def test_age_child_without_child_seat_and_adult_height():
    # Tall adult-sized box labeled child without child_seat -> flagged
    bad = _box(seat="S5", age="child", can_review=True, bbox=[518.0, 104.0, 820.0, 640.0])
    issues = check_age_size_consistency([bad], IMGS)
    assert [i["rule_id"] for i in issues] == ["X_AGE_CHILD_NO_SEAT"]

    # Real child sitting inside a child_seat -> quiet even if tall
    cs = _box(uid="cs1", label="child_seat", seat="S5", bbox=[550.0, 180.0, 860.0, 640.0])
    assert check_age_size_consistency([bad, cs], IMGS) == []

    # Small child without child_seat (h/H < 0.65) -> quiet
    small = _box(seat="S3", age="child", can_review=True, bbox=[100.0, 250.0, 340.0, 550.0])
    assert check_age_size_consistency([small], IMGS) == []


def test_pose_oms_alignment_catches_missing_box_duplicate_outside_and_missing_pose():
    p_s3 = _box(uid="b1", seat="S3", bbox=[50.0, 100.0, 350.0, 620.0])
    p_s5 = _box(uid="b2", seat="S5", bbox=[550.0, 100.0, 880.0, 620.0])

    # 1. Duplicate skeletons on S3, one actually located over S5 -> X_POSE_DUP_SEAT + X_POSE_OUTSIDE_BOX
    sk_s3 = _skeleton(uid="p1", seat="S3", cx=200.0)
    sk_wrong_seat = _skeleton(uid="p2", seat="S3", cx=720.0)
    manifest = {"d22_wa01.jpg": {"pose_required": True}}
    issues = check_pose_oms_alignment([p_s3, p_s5], [sk_s3, sk_wrong_seat], IMGS, manifest)
    rule_ids = {i["rule_id"] for i in issues}
    assert {"X_POSE_DUP_SEAT", "X_POSE_OUTSIDE_BOX", "X_POSE_MISSING"} <= rule_ids

    # 2. Skeleton at S4 when no person at S4 -> X_POSE_NO_PERSON_BOX (ERROR)
    sk_orphan = _skeleton(uid="p3", seat="S4", cx=480.0)
    orphan_issues = check_pose_oms_alignment([p_s3], [sk_orphan], IMGS)
    assert any(i["rule_id"] == "X_POSE_NO_PERSON_BOX" and i["severity"] == "ERROR" for i in orphan_issues)

    # 3. Clean alignment -> 0 issues
    sk_s5 = _skeleton(uid="p2", seat="S5", cx=720.0)
    assert check_pose_oms_alignment([p_s3, p_s5], [sk_s3, sk_s5], IMGS, manifest) == []


def test_pose_lr_anatomy_catches_systemic_swap_and_tolerates_crossed_wrists():
    # Valid image-R/L skeleton -> quiet
    ok = _skeleton(swapped_lr=False)
    assert check_pose_lr_anatomy([ok], IMGS) == []

    # Systemic COCO/anatomical swap -> flagged
    swapped = _skeleton(swapped_lr=True)
    issues = check_pose_lr_anatomy([swapped], IMGS)
    assert [i["rule_id"] for i in issues] == ["X_POSE_LR_ANATOMY"]

    # Single crossed wrist only (like d22_wa03 S3 reaching left) -> quiet
    crossed = _skeleton(swapped_lr=False)
    for pt in crossed["points"]:
        if pt["id"] == 10:
            pt["x"] = 40.0
        elif pt["id"] == 11:
            pt["x"] = 180.0
    assert check_pose_lr_anatomy([crossed], IMGS) == []


def test_dark_region_review_flags_only_underexposed_seat(tmp_path):
    arr = np.full((640, 960), 120, dtype=np.uint8)
    arr[280:620, 0:340] = 8  # pitch-dark S3 bench region
    Image.fromarray(arr).save(tmp_path / "d22_wa01.jpg")
    issues = check_dark_regions(IMGS, tmp_path, SEAT, luma_threshold=10.0)
    assert len(issues) == 1
    assert issues[0]["rule_id"] == "X_DARK_REGION_REVIEW"
    assert issues[0]["seat"] == "S3"


def test_iaa_oms_and_pose_centroid_matching_robust_to_seat_typo(tmp_path):
    img_oms_p1 = [{
        "name": "d22_wa08.jpg", "width": 960, "height": 640,
        "boxes": [
            {"label": "person", "bbox": [100, 240, 360, 560], "occluded": False,
             "attributes": {"seat": "S3", "age": "child", "belt": "not_fastened", "can_review": "false"}},
            {"label": "person", "bbox": [530, 90, 960, 640], "occluded": True,
             "attributes": {"seat": "S5", "age": "adult", "belt": "not_fastened", "can_review": "false"}},
        ],
        "poses": [],
    }]
    img_oms_p2 = [{
        "name": "d22_wa08.jpg", "width": 960, "height": 640,
        "boxes": [
            {"label": "person", "bbox": [96, 244, 362, 562], "occluded": False,
             "attributes": {"seat": "S3", "age": "child", "belt": "not_fastened", "can_review": "true"}},
            {"label": "person", "bbox": [528, 92, 960, 640], "occluded": False,
             "attributes": {"seat": "S5", "age": "adult", "belt": "not_fastened", "can_review": "false"}},
        ],
        "poses": [],
    }]
    oms1, oms2 = tmp_path / "oms1.xml", tmp_path / "oms2.xml"
    write_images_xml(img_oms_p1, oms1)
    write_images_xml(img_oms_p2, oms2)
    oms_iaa = compare_oms_passes(oms1, oms2)
    assert oms_iaa["total_matched"] == 2
    assert oms_iaa["mean_iou"] > 0.95
    assert oms_iaa["attribute_agreement"]["can_review"]["rate"] == 0.5
    assert oms_iaa["attribute_agreement"]["occluded"]["rate"] == 0.5

    # Pose pass 2 forgets seat=S5 (writes S3) -> centroid matching still pairs S5 correctly & reports 1 seat mismatch
    sk1 = _skeleton(seat="S5", cx=720.0)
    sk2 = _skeleton(seat="S3", cx=722.0)
    pose1, pose2 = tmp_path / "p1.xml", tmp_path / "p2.xml"
    write_images_xml([{"name": "d22_wa08.jpg", "width": 960, "height": 640, "boxes": [], "poses": [{"label": "person", "attributes": {"seat": "S5"}, "points": sk1["points"]}]}], pose1)
    write_images_xml([{"name": "d22_wa08.jpg", "width": 960, "height": 640, "boxes": [], "poses": [{"label": "person", "attributes": {"seat": "S3"}, "points": sk2["points"]}]}], pose2)
    pose_iaa = compare_pose_passes(pose1, pose2, THR)
    assert pose_iaa["n_paired_skeletons"] == 1
    assert pose_iaa["seat_attr_mismatches"] == 1
    assert pose_iaa["overall_state_accuracy"] == 1.0
    assert pose_iaa["overall_visible_pck_5px"] == 1.0

    # CLI smoke test
    out_json = tmp_path / "iaa.json"
    code = main([
        "iaa", "--oms-p1", str(oms1), "--oms-p2", str(oms2),
        "--pose-p1", str(pose1), "--pose-p2", str(pose2),
        "--config", str(ROOT / "config/lab.yaml"),
        "--out", str(out_json),
    ])
    assert code == 0
    assert json.loads(out_json.read_text(encoding="utf-8"))["oms"]["total_matched"] == 2

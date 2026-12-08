"""Inter-Annotator Agreement (IAA) comparator for Day 22 OMS & Pose 17 overlap sets."""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

from oms_lab.match import match_boxes
from oms_lab.normalize import load_manifest_by_name, normalize_xml
from oms_lab.pose_score import score_pose


def _pose_centroid(sk: dict[str, Any]) -> tuple[float, float] | None:
    xs = [float(p["x"]) for p in sk["points"] if p["state"] != "outside" and p.get("x") is not None]
    ys = [float(p["y"]) for p in sk["points"] if p["state"] != "outside" and p.get("y") is not None]
    if not xs:
        return None
    return (sum(xs) / len(xs), sum(ys) / len(ys))


def compare_oms_passes(
    pass1_xml: Path,
    pass2_xml: Path,
    *,
    manifest_path: Path | None = None,
    min_iou: float = 0.5,
) -> dict[str, Any]:
    """Compare Pass 1 and Pass 2 OMS XMLs on their intersecting image set."""
    manifest = load_manifest_by_name(manifest_path) if manifest_path else {}
    p1 = normalize_xml(pass1_xml, manifest)
    p2 = normalize_xml(pass2_xml, manifest)

    p1_uid2fn = {r["image_uid"]: r["file_name"] for r in p1["images"]}
    p2_uid2fn = {r["image_uid"]: r["file_name"] for r in p2["images"]}
    common_files = sorted(set(p1_uid2fn.values()) & set(p2_uid2fn.values()))

    p1_by_fn: dict[str, list[dict[str, Any]]] = {fn: [] for fn in common_files}
    p2_by_fn: dict[str, list[dict[str, Any]]] = {fn: [] for fn in common_files}
    for b in p1["boxes"]:
        fn = p1_uid2fn[b["image_uid"]]
        if fn in p1_by_fn:
            p1_by_fn[fn].append(b)
    for b in p2["boxes"]:
        fn = p2_uid2fn[b["image_uid"]]
        if fn in p2_by_fn:
            p2_by_fn[fn].append(b)

    per_image = []
    ious = []
    attr_agree = {k: [0, 0] for k in ("label", "seat", "age", "belt", "occluded", "can_review")}
    total_matched = total_only_p1 = total_only_p2 = 0

    for fn in common_files:
        res = match_boxes(p1_by_fn[fn], p2_by_fn[fn], min_iou=min_iou)
        total_matched += len(res["matches"])
        total_only_p1 += len(res["unmatched_gold"])
        total_only_p2 += len(res["unmatched_pred"])
        pair_details = []
        for m in res["matches"]:
            g, p = m["gold"], m["pred"]
            ious.append(m["iou"])
            diffs = {}
            for k in ("label", "seat", "occluded"):
                attr_agree[k][1] += 1
                if g.get(k) == p.get(k):
                    attr_agree[k][0] += 1
                else:
                    diffs[k] = {"pass1": g.get(k), "pass2": p.get(k)}
            if g.get("label") == "person" and p.get("label") == "person":
                for k in ("age", "belt", "can_review"):
                    attr_agree[k][1] += 1
                    if g.get(k) == p.get(k):
                        attr_agree[k][0] += 1
                    else:
                        diffs[k] = {"pass1": g.get(k), "pass2": p.get(k)}
            pair_details.append({
                "label": g["label"],
                "seat_p1": g.get("seat"),
                "seat_p2": p.get("seat"),
                "iou": round(m["iou"], 4),
                "diffs": diffs,
            })
        per_image.append({
            "file_name": fn,
            "n_pass1": len(p1_by_fn[fn]),
            "n_pass2": len(p2_by_fn[fn]),
            "matched": len(res["matches"]),
            "only_pass1": len(res["unmatched_gold"]),
            "only_pass2": len(res["unmatched_pred"]),
            "pairs": pair_details,
        })

    return {
        "n_overlap_images": len(common_files),
        "overlap_images": common_files,
        "total_matched": total_matched,
        "total_only_pass1": total_only_p1,
        "total_only_pass2": total_only_p2,
        "mean_iou": round(sum(ious) / len(ious), 4) if ious else None,
        "min_iou": round(min(ious), 4) if ious else None,
        "attribute_agreement": {
            k: {"agree": num, "total": den, "rate": round(num / den, 4) if den else None}
            for k, (num, den) in attr_agree.items()
        },
        "per_image": per_image,
    }


def compare_pose_passes(
    pass1_xml: Path,
    pass2_xml: Path,
    thresholds: dict[str, Any],
    *,
    manifest_path: Path | None = None,
) -> dict[str, Any]:
    """Compare Pass 1 and Pass 2 Pose 17 XMLs by nearest-centroid pairing (robust to seat typos)."""
    manifest = load_manifest_by_name(manifest_path) if manifest_path else {}
    p1 = normalize_xml(pass1_xml, manifest)
    p2 = normalize_xml(pass2_xml, manifest)

    p1_uid2fn = {r["image_uid"]: r["file_name"] for r in p1["images"]}
    p2_uid2fn = {r["image_uid"]: r["file_name"] for r in p2["images"]}
    common_files = sorted(set(p1_uid2fn.values()) & set(p2_uid2fn.values()))

    p1_by_fn: dict[str, list[dict[str, Any]]] = {fn: [] for fn in common_files}
    p2_by_fn: dict[str, list[dict[str, Any]]] = {fn: [] for fn in common_files}
    for sk in p1["poses"]:
        fn = p1_uid2fn[sk["image_uid"]]
        if fn in p1_by_fn:
            p1_by_fn[fn].append(sk)
    for sk in p2["poses"]:
        fn = p2_uid2fn[sk["image_uid"]]
        if fn in p2_by_fn:
            p2_by_fn[fn].append(sk)

    per_skeleton = []
    seat_mismatches = 0
    state_hits = state_tot = vis_hits = vis_tot = occ_hits = occ_tot = 0

    for fn in common_files:
        s1_list = sorted(p1_by_fn[fn], key=lambda s: (_pose_centroid(s) or (0.0, 0.0))[0])
        s2_list = sorted(p2_by_fn[fn], key=lambda s: (_pose_centroid(s) or (0.0, 0.0))[0])
        used2: set[int] = set()
        for sk1 in s1_list:
            c1 = _pose_centroid(sk1)
            best_j, best_d = None, float("inf")
            for j, sk2 in enumerate(s2_list):
                if j in used2:
                    continue
                c2 = _pose_centroid(sk2)
                if c1 is None or c2 is None:
                    continue
                d = math.hypot(c1[0] - c2[0], c1[1] - c2[1])
                if d < best_d:
                    best_d, best_j = d, j
            if best_j is None or best_d > 150.0:
                continue
            used2.add(best_j)
            sk2 = s2_list[best_j]
            if sk1.get("seat") != sk2.get("seat"):
                seat_mismatches += 1
            sc = score_pose(sk1["points"], sk2["points"], thresholds)
            state_tot += sc["state_support"]
            state_hits += round((sc["state_accuracy"] or 0.0) * sc["state_support"])
            vis_tot += sc["visible_support"]
            vis_hits += round((sc["visible_pck"] or 0.0) * sc["visible_support"])
            occ_tot += sc["occluded_support"]
            occ_hits += round((sc["occluded_pck"] or 0.0) * sc["occluded_support"])

            # Collect per-point discrepancies
            pa = {p["id"]: p for p in sk1["points"]}
            pb = {p["id"]: p for p in sk2["points"]}
            pt_diffs = []
            for pid in range(1, 18):
                u, v = pa[pid], pb[pid]
                dist = None
                if u["state"] != "outside" and v["state"] != "outside" and u["x"] is not None and v["x"] is not None:
                    dist = round(math.hypot(float(u["x"]) - float(v["x"]), float(u["y"]) - float(v["y"])), 1)
                if u["state"] != v["state"] or (dist is not None and dist > float(thresholds["pose_visible_tol_px"])):
                    pt_diffs.append({"id": pid, "p1_state": u["state"], "p2_state": v["state"], "dist_px": dist})

            per_skeleton.append({
                "file_name": fn,
                "seat_pass1": sk1.get("seat"),
                "seat_pass2": sk2.get("seat"),
                "centroid_dist_px": round(best_d, 1),
                "state_accuracy": round(sc["state_accuracy"], 4) if sc["state_accuracy"] is not None else None,
                "visible_pck_5px": round(sc["visible_pck"], 4) if sc["visible_pck"] is not None else None,
                "occluded_pck_20px": round(sc["occluded_pck"], 4) if sc["occluded_pck"] is not None else None,
                "n_point_diffs": len(pt_diffs),
                "point_diffs": pt_diffs,
            })

    return {
        "n_overlap_images": len(common_files),
        "overlap_images": common_files,
        "n_paired_skeletons": len(per_skeleton),
        "seat_attr_mismatches": seat_mismatches,
        "overall_state_accuracy": round(state_hits / state_tot, 4) if state_tot else None,
        "overall_visible_pck_5px": round(vis_hits / vis_tot, 4) if vis_tot else None,
        "overall_occluded_pck_20px": round(occ_hits / occ_tot, 4) if occ_tot else None,
        "per_skeleton": per_skeleton,
    }

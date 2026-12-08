# Bonus Tool & Experiment — `oms_bonus_qc` (Nhóm 046 · `class-a`)

Bộ công cụ **chỉ đọc (read-only)** hỗ trợ kiểm tra chéo OMS + Pose 17 (`X_*`) và đo đồng thuận độc lập (IAA) giữa lượt gán 1 và lượt gán 2 trên bộ ảnh `class-a` (`d22_wa01.jpg`–`d22_wa20.jpg`), chỉ dùng các thư viện sẵn có trong `requirements.txt` (`PyYAML`, `defusedxml`, `numpy`, `Pillow`, `pytest`).

---

## 1. Động cơ thiết kế & Các luật bổ sung (`X_*`)

Checker nền (`oms_lab check`) kiểm tra schema, tọa độ khung và các cờ review cơ bản, nhưng không phát hiện các lỗi ngữ nghĩa / liên kết chéo giữa OMS và Pose 17 hoặc lỗi do vùng ảnh tối. `src/oms_bonus_qc/checker.py` bổ sung 8 luật không trùng lặp với checker nền:

| Mã luật | Mức độ | Mục đích & tiêu chí |
|---|---|---|
| `X_SEAT_BAND_MISMATCH` | `REVIEW` | Tâm ngang `cx / W` của box rơi rõ vào dải ghế khác trong `zoe_rear.json` (ngoài biên mờ `±0.04`). |
| `X_AGE_CHILD_NO_SEAT` | `REVIEW` | Box `person` gán `age=child` nhưng không có `child_seat` cùng ghế và chiều cao `h / H >= 0.65`. |
| `X_POSE_NO_PERSON_BOX` | `ERROR` | Skeleton mang `seat` không có box `person` tương ứng trên cùng ảnh. |
| `X_POSE_DUP_SEAT` | `REVIEW` | Số skeleton trên cùng `(image, seat)` lớn hơn số box `person` trên `(image, seat)`. |
| `X_POSE_OUTSIDE_BOX` | `REVIEW` | Dưới 50% số khớp `visible`/`occluded` của skeleton nằm trong box `person` cùng ghế (đệm 15 px). |
| `X_POSE_MISSING` | `REVIEW` | Box `person` trên ảnh `pose_required=true` chưa có skeleton (nhắc reviewer xác nhận `OUT_OF_SCOPE` hay thiếu pose). |
| `X_POSE_LR_ANATOMY` | `REVIEW` | Đảo trái/phải có hệ thống theo hướng ảnh (`ID chẵn < ID lẻ`) trên ≥ 2 cặp trục thân/mặt (`2–3`, `4–5`, `6–7`, `12–13`), tránh báo giả khi chỉ vắt chéo 1 cổ tay. |
| `X_DARK_REGION_REVIEW` | `REVIEW` | Độ sáng trung bình (`mean_luma`) vùng băng ghế `S3`/`S5` (`y ∈ [0.45H, 0.95H]`) thấp hơn ngưỡng hiệu chuẩn (`10.0 / 255`), nhắc reviewer bật tăng gamma để tránh sót `child_seat`, trẻ sơ sinh hoặc đánh nhầm `belt`. |

Module thứ hai (`src/oms_bonus_qc/iaa.py`) đo đồng thuận độc lập **lượt 1 vs lượt 2**:
- **OMS:** ghép box theo IoU ≥ 0.50, báo cáo `mean_iou`, `min_iou` và tỉ lệ đồng thuận từng thuộc tính (`label`, `seat`, `age`, `belt`, `occluded`, `can_review`).
- **Pose 17:** ghép skeleton theo khoảng cách tâm khớp nhỏ nhất (ổn định ngay cả khi annotator quên đổi thuộc tính `seat` mặc định trong CVAT), tính `state_accuracy`, `visible_pck_5px`, `occluded_pck_20px` và liệt kê từng khớp lệch > 5 px hoặc khác trạng thái.

---

## 2. Lệnh chạy lại (từ thư mục gốc repo sau khi kích hoạt `.venv`)

```bash
# 1. Chạy bộ unit test của công cụ bonus (6 nhóm test: valid, invalid, boundary, IAA, CLI)
python -m pytest -q src/oms_bonus_qc/test_bonus_qc.py

# 2. Chạy extended check trên bản before và after (không cần ảnh JPEG cho 7 luật cấu trúc/ngữ nghĩa)
python -m src.oms_bonus_qc check --input work/before --out reports/x_before_geom --config config/lab.yaml --manifest qc/pack_manifest.jsonl
python -m src.oms_bonus_qc check --input work/after  --out reports/x_after_geom  --config config/lab.yaml --manifest qc/pack_manifest.jsonl

# 3. Chạy đầy đủ kèm kiểm tra vùng ảnh tối (cần đã cài gói class-a vào data/images/)
python -m src.oms_bonus_qc check --input work/after --out reports/x_after --config config/lab.yaml --manifest qc/pack_manifest.jsonl --images-dir data/images --luma-threshold 10.0

# 4. Chạy đo đồng thuận IAA khi có 2 file XML lượt 2 của Người D trên máy cục bộ
python -m src.oms_bonus_qc iaa \
  --oms-p1 exports/before/oms.xml --oms-p2 <path>/oms_binh.xml \
  --pose-p1 exports/before/pose.xml --pose-p2 <path>/pose_binh.xml \
  --config config/lab.yaml --manifest qc/pack_manifest.jsonl \
  --out reports/iaa_before_vs_d.json
```

---

## 3. Kết quả thí nghiệm trên bộ ảnh `class-a` (Nhóm 046)

### 3.1. Extended cross-check: `work/before` → `work/after`

Trên cùng bộ dữ liệu mà `oms_lab check` nền chỉ báo 1 lỗi (`E_POSE_GEOM` ở `d22_wa09.jpg`), `oms_bonus_qc` bắt thêm **6 cờ ngữ nghĩa/liên kết chéo** có thật trên `work/before`:

| Ảnh | Luật bắt được trên `before` | Bản chất lỗi xác nhận khi reviewer soi ảnh | Trạng thái trên `after` |
|---|---|---|---|
| `d22_wa02.jpg` | `X_SEAT_BAND_MISMATCH` | `person` nằm hẳn ở bên phải (`cx = 0.759`) nhưng gán nhầm `seat=S3` | **Đã sửa** (`seat=S5`, 0 cờ) |
| `d22_wa03.jpg` | `X_AGE_CHILD_NO_SEAT` | `person` S5 cao `0.84H`, không có `child_seat`, thực chất là người lớn áo đỏ đô | **Đã sửa** (`age=adult`, 0 cờ) |
| `d22_wa03.jpg` | `X_POSE_DUP_SEAT` + `X_POSE_OUTSIDE_BOX` (×2) + `X_POSE_MISSING` | Trùng 2 skeleton ở S5 và cả 3 skeleton đều để `seat=S3` | **Đã sửa** (còn 2 skeleton đúng `S3`/`S5`, 0 cờ) |
| `d22_wa05.jpg` | *(sau khi cứu trẻ sơ sinh từ box `item`)* → `X_POSE_MISSING` | Trẻ sơ sinh ở S3 chìm đầu trong bóng tối đặc, không đủ mốc đầu (`OUT_OF_SCOPE`) | **Giữ nguyên có bằng chứng** (`1` cờ review hợp lệ) |

### 3.2. Hiệu chuẩn ngưỡng vùng tối `X_DARK_REGION_REVIEW`

- Với ngưỡng thô `mean_luma < 25.0`, có tới `29/40` vùng ghế bị báo do nội thất SVIRO nhìn chung hơi tối (nhiều nhiễu cho reviewer).
- Hạ ngưỡng xuống **`mean_luma < 10.0`** rút gọn còn **`10/40` vùng ghế** trên 8 ảnh (`wa04 S3`, `wa05 S3/S5`, `wa09 S3`, `wa10 S3/S5`, `wa12 S3`, `wa13 S3`, `wa16 S3`, `wa18 S3`), giữ **recall 100% (4/4)** với toàn bộ các ca bóng tối dễ gây lỗi nặng:
  - `d22_wa05.jpg` (`S3 mean_luma=8.3`): phát hiện trẻ sơ sinh + ghế sơ sinh từng bị gán nhầm thành `item`.
  - `d22_wa09.jpg` (`S3 mean_luma=1.3`): kiểm chứng `child_seat` trống không sót trẻ.
  - `d22_wa12.jpg` (`S3 mean_luma=3.1`): xác nhận ngực tối thiếu bằng chứng dây an toàn → `belt=unknown`.
  - `d22_wa16.jpg` (`S3 mean_luma=1.9`): xác nhận túi xách đen là `item`, không phải `person`.

### 3.3. Đồng thuận độc lập IAA lượt 1 (`before`) vs lượt 2 (Nguyễn Trọng Bình)

- **OMS (5 ảnh overlap: `w08, w11, w13, w15, w17` — `14/14` box khớp, `0` thiếu, `0` thừa):**
  - `mean_iou = 0.9646`, `min_iou = 0.8051` (túi xách `d22_wa13.jpg` S5 — reviewer đối chiếu ảnh và giữ biên prelabel gốc).
  - Đồng thuận thuộc tính: `label = 100%` (`14/14`), `seat = 100%` (`14/14`), `age = 100%` (`8/8`), `belt = 100%` (`8/8`), `can_review = 87.5%` (`7/8`, phát hiện `d22_wa08.jpg` thiếu `can_review=true`), `occluded = 42.9%` (`6/14`, lộ rõ khác biệt quy ước cắt biên giữa C và D → reviewer chuẩn hóa thống nhất `occluded=1` khi chạm biên ảnh).
- **Pose 17 (3 ảnh overlap: `w08, w13, w20` — `4/4` skeleton ghép thành công theo tâm khớp):**
  - `seat_attr_mismatches = 2` (phát hiện Bình quên đổi `seat=S5` ở `wa08` và `wa20` mà không làm hỏng phép ghép).
  - `overall_state_accuracy = 86.76%` (`59/68` khớp), `overall_visible_pck_5px = 67.92%` (`36/53` khớp trong ±5 px), `overall_occluded_pck_20px = 100.0%` (`3/3`).

---

## 4. Cách reviewer đối chiếu & Giới hạn quan sát được

- **Quy trình đối chiếu:** Mọi cờ `X_*` đều ở mức `REVIEW` (trừ `X_POSE_NO_PERSON_BOX` là `ERROR` cấu trúc); công cụ **không tự sửa XML**. Reviewer mở ảnh gốc (và ảnh tăng gamma 0.45 khi có `X_DARK_REGION_REVIEW`), đối chiếu từng cờ với `docs/GUIDELINE.md`, rồi ghi kết quả vào `qc/review_log.csv`.
- **Giới hạn & đánh đổi FP/FN:**
  1. `X_SEAT_BAND_MISMATCH` chỉ kiểm tra hình chiếu ngang `cx / W`, không thay thế quy tắc "đặt theo vị trí hông" khi hành khách ngả người mạnh sang ghế bên cạnh (có thể tạo FP ở tư thế nằm ngang).
  2. `X_AGE_CHILD_NO_SEAT` không phát hiện được trẻ ngồi không dùng ghế trẻ nếu chiều cao `< 0.65H`, và có thể tạo FP cho thiếu niên lớn không ngồi `child_seat`; vì vậy chỉ dùng làm gợi ý review.
  3. `X_DARK_REGION_REVIEW` đo theo độ sáng tuyệt đối của ảnh SVIRO; ở camera xe thật có ánh sáng NIR/HDR cần hiệu chuẩn lại ngưỡng hoặc dùng phân vị cục bộ thay cho ngưỡng cố định `10.0`.
  4. Không có detector nhận diện vật thể nên công cụ không tự biết có bỏ sót `person` ở vùng sáng; phát hiện sót trẻ ở `d22_wa05.jpg` vẫn bắt buộc có mắt người kiểm tra sau khi được `X_DARK_REGION_REVIEW` nhắc tăng sáng.

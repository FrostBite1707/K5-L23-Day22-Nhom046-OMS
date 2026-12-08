# Báo cáo nhóm Day 22 OMS — Nhóm 046 (`class-a`)

---

## Seat map và bộ dữ liệu

- **Ca & gói dữ liệu:** Ca sáng (`class-a`, gói `class-a-student`), gồm **20 ảnh bài làm** kích thước gốc `960 × 640` (`d22_wa01.jpg`–`d22_wa20.jpg`), kiểm toàn vẹn SHA-256 bằng `python -m oms_lab install-pack` và lưu manifest tại [`qc/pack_manifest.jsonl`](../../qc/pack_manifest.jsonl). Toàn bộ ảnh JPEG của gói lớp và `work_noisy.xml` được giữ cục bộ trên máy, không commit lên fork public.
  - **Phạm vi OMS (20 ảnh):** `w01`–`w10` là ảnh trống (`prelabel=none`, vẽ mới); `w11`–`w20` có nhãn khởi tạo lỗi (`prelabel=noisy` từ `work_noisy.xml`, sửa theo ảnh và guideline).
  - **Phạm vi Pose 17 (8 ảnh, `pose_required=true`):** `d22_wa01.jpg`, `d22_wa03.jpg`, `d22_wa04.jpg`, `d22_wa05.jpg`, `d22_wa08.jpg`, `d22_wa09.jpg`, `d22_wa13.jpg`, `d22_wa20.jpg`.
  - **Tập gán độc lập lần 2 (Người D):** 5 ảnh OMS (`w08`, `w11`, `w13`, `w15`, `w17`) và 3 ảnh Pose 17 (`w08`, `w13`, `w20`), thực hiện trên task CVAT tách biệt trước khi reviewer mở đối chiếu.
  - **Calibration (không nộp):** 4 ảnh `d22_c01.jpg`–`d22_c04.jpg` được cả nhóm thống nhất quy ước trước khi gán.
- **Seat map áp dụng:** [`config/seat_maps/zoe_rear.json`](../../config/seat_maps/zoe_rear.json) (`id: zoe_rear_v1`, camera `sviro_zoe_rear` nhìn hàng ghế sau Renault Zoe):
  - `S1` (ghế lái), `S2` (ghế phụ): **`not_present`** — không nhìn thấy, gán vào sẽ phát sinh lỗi `E_SEAT_LAYOUT`.
  - `S3` (trái ảnh), `S4` (giữa băng sau), `S5` (phải ảnh): **`observable`** — gán theo vị trí đặt hông (trong 20 ảnh `class-a`, ghế giữa `S4` đều trống nhưng vẫn là ghế hợp lệ).
- **Nguồn dữ liệu & giấy phép SVIRO:** Ảnh tổng hợp (`capture_kind=synthetic`, `subject_kind=synthetic_person`) từ bộ **SVIRO** (Renault Zoe, tập train, DFKI — Dias da Cruz et al., WACV 2020), phát hành theo giấy phép **CC BY-NC-SA 4.0** ([`data/licenses/SVIRO.md`](../../data/licenses/SVIRO.md)). Bộ ảnh không có hành khách thật (`real_child_support=0`), không dùng búp bê làm trẻ, và gold nguồn không có nhãn dây an toàn được duyệt trước (`belt_adjudicated=false`) nên bằng chứng `belt` được nhóm kiểm trực tiếp trên ảnh và ghi nhận trong phiếu QC 4.

---

## Before/after và ca khó

### 1. Tổng hợp biến động định lượng (`work_noisy` → `before` → `after`)

| Giai đoạn | Số ảnh | Số box OMS | Số skeleton Pose | `oms_lab` ERROR | `oms_lab` REVIEW | Bonus `X_*` (cấu trúc/ngữ nghĩa) |
|---|---:|---:|---:|---:|---:|---:|
| Prelabel `work_noisy.xml` (`w11`–`w20`) | 10 | 19 | 0 | **3** (`E_SEAT_LAYOUT`×1, `E_SCHEMA`×2) | 1 (`R_DUP_SEAT`) | — |
| Lượt 1 `exports/before/` (20 OMS + 8 Pose) | 20 | 40 | 10 | **1** (`E_POSE_GEOM`) | 8 (`R_CHILD_REVIEW_FLAG`×1, `R_PENDING`×7) | **6** (`X_SEAT_BAND_MISMATCH`, `X_AGE_CHILD_NO_SEAT`, `X_POSE_DUP_SEAT`, `X_POSE_OUTSIDE_BOX`×2, `X_POSE_MISSING`) |
| Bản cuối `exports/after/` (20 OMS + 8 Pose) | 20 | **41** (`20` person, `15` child_seat, `6` item) | **9** | **0** | 9 (`R_PENDING`×8 của 8 box `child` xác nhận + `R_SCOPE`×1 hợp lệ) | **1** (`X_POSE_MISSING` ở `d22_wa05.jpg` đã xác nhận `OUT_OF_SCOPE`) |

### 2. Phân loại lỗi cố ý đã sửa từ `work_noisy.xml` (`w11`–`w20` — đóng góp của Lê Đức Tường)

- **Sai mã ghế `not_present` (`E_SEAT_LAYOUT`):** `d22_wa11.jpg` gán `seat=S1` cho người ở `S3` → sửa `S3`.
- **Thiếu thuộc tính bắt buộc `belt` (`E_SCHEMA`):** `d22_wa12.jpg` (`S3`) và `d22_wa19.jpg` (`S5`) thiếu thẻ `belt` → bổ sung `belt=unknown` (vùng ngực tối `wa12`) và `belt=not_fastened` (`wa19`).
- **Trùng lặp box (`R_DUP_SEAT`):** `d22_wa14.jpg` có 2 box `person` chồng khít tại `S3` → xóa box thừa.
- **Lỗi ngữ nghĩa phải nhìn ảnh (checker không tự bắt):**
  - Nhầm `item` thành `person`: thùng carton (`wa12` S5), túi xách đen (`wa16` S3), ba lô đỏ (`wa19` S3) → đổi về `item`.
  - Nhầm `age=child` thành `adult`: trẻ ngồi ghế trẻ ở `wa15` S5 → sửa `age=child`, `can_review=true`.
  - Thiếu đối tượng: thiếu `person` S5 (`wa11`), thiếu `child_seat` S5 (`wa15`), thiếu `person` trẻ trong `child_seat` (`wa13`, `wa17`, `wa18`, `wa20`).
  - Sai `belt=unknown` khi thấy rõ dây đỏ treo trên trụ C: sửa sang `not_fastened` ở `wa11`, `wa14`, `wa15`.

### 3. Các lỗi nghiêm trọng & bất đồng lượt 1 vs lượt 2 do Reviewer xử lý (`before` → `after`)

Toàn bộ chi tiết 17 mục được ghi đầy đủ trong [`qc/review_log.csv`](../../qc/review_log.csv):

1. **`d22_wa05.jpg` (Ca cứu lỗi Rework nghiêm trọng nhất):** Trên ảnh gốc rất tối (`mean_luma(S3) = 8.3`), lượt `before` gán nhầm thành 1 box `item` và bỏ sót `child_seat`. Khi tăng gamma `0.45` / gain `8×` và đối chiếu hình học ghế sơ sinh ở `d22_wa18.jpg` S3, Reviewer xác nhận có **1 ghế sơ sinh (`child_seat`, `S3`, `[0, 360, 387, 639]`, `occluded=1`)** và **1 trẻ sơ sinh (`person`, `S3`, `[160, 378, 342, 595]`, `age=child`, `belt=unknown`, `can_review=true`, `occluded=0`)**. Việc phát hiện sớm giúp tránh điều kiện **Rework** (bỏ sót/gán nhầm trẻ thành lớp khác).
2. **`d22_wa02.jpg` (`3b9f1166138f40e0-b1`):** `person` ở nửa phải ảnh (`x = 508.4..948.7`, `cx/W = 0.759`) bị để nhầm `seat=S3` → sửa sang **`seat=S5`** và `occluded=1`.
3. **`d22_wa03.jpg` (`9a8d59567e9aa209-b1`, `-p1..-p3`):**
   - OMS: `person` ở `S5` bị gán nhầm `age=child`, `can_review=true`; đối chiếu ảnh cho thấy cùng mô hình người lớn áo len đỏ đô như `d22_wa08.jpg` S5 → sửa **`age=adult`, `can_review=false`**.
   - Pose: lượt `before` có 3 skeleton đều mang `seat=S3` (gồm 1 skeleton trùng bị lệch đầu/tay ở `S5`). Reviewer xóa bản lệch `p1`, giữ bản chính xác `p3` và sửa **`seat=S5`**, đồng thời tinh chỉnh vai trái (`7`) và tai phải (`4`, `occluded`) trên skeleton `S3` (`p2`).
4. **`d22_wa08.jpg` (Bất đồng B vs D trên OMS & Pose):**
   - OMS: lượt 1 (Phi) để `can_review=false` trên trẻ S3 (`R_CHILD_REVIEW_FLAG`), lượt 2 (Bình) bật `can_review=true` → chốt **`can_review=true`** (`2e0451039b057f52-b2`).
   - Pose: đo IAA giữa Phi và Bình cho thấy `state_accuracy = 82.4%` trên cả S3 và S5 (và Bình quên đổi `seat=S5`). Soi zoom 2× cho thấy ở S3 bản của Bình phát hiện đúng tay trái chống cằm (khuỷu `9`, cổ tay `11`), vai `7` và cổ chân `16` → chốt theo bản Bình (`seat=S3`); ở S5 giữ bản Phi (`seat=S5`, gối `14/15` đặt `outside` do cắt biên dưới) và bổ sung hông phải `12` (`visible`) cùng tâm vai `6, 7` từ bản Bình.
5. **`d22_wa09.jpg` (`bfbfd55b1e3ce714-p1` — `E_POSE_GEOM` → `R_SCOPE`):** Lượt `before` đặt điểm `11` là `visible` tại `y = 640.86 > 640` gây **ERROR** `E_POSE_GEOM`. Soi zoom 2× xác nhận cổ tay trái khuất hẳn dưới biên ảnh → đổi điểm `11` sang **`outside=1`** và chỉnh tai trái `5` về đúng vị trí tai `(930, 375)`. Đồng thời tăng gamma xác nhận `child_seat` ở `S3` là **ghế trống**.
6. **`d22_wa12.jpg` (`aa8c7f45444d6f79-b1`):** Đồng bộ `belt` từ `not_fastened` về **`unknown`** khớp với vùng ngực chìm bóng tối trên ảnh và báo cáo của Tường.
7. **Đối chiếu độc lập OMS trên 5 ảnh overlap (`w08, w11, w13, w15, w17`) & Pose trên 3 ảnh overlap (`w08, w13, w20`):**
   - OMS: `14/14` box khớp (0 thiếu, 0 thừa), `mean_iou = 0.9646`, `label/seat/age/belt` đồng thuận **100%**. Bất đồng chính nằm ở cờ `occluded` (`42.9%`: C để `1` cho box chạm biên ảnh, D để `0`) → Reviewer chuẩn hóa thống nhất **`occluded=1`** cho mọi box chạm biên khung (đồng nhất `demo/checkpoints/D1_annotated.xml`). Riêng túi xách `d22_wa13.jpg` S5 (`IoU = 0.805`) được kiểm trên ảnh và giữ theo biên prelabel gốc `[577, 312, 821, 524]`.
   - Pose (`w13`, `w20`): `w13` S3 đạt `state_acc = 94.1%`, `vis_pck = 86.7%` — zoom 2× thấy rõ cổ chân phải `16` nên giữ bản Phi; `w20` S5 đạt `state_acc = 88.2%` — giữ bản Phi (`seat=S5`) và tinh chỉnh cổ tay phải `10` về sát cổ tay áo `(737.0, 394.5)` theo bản Bình.

### 4. Tổng hợp lỗi thường gặp ở Pose 17 & các ca chưa đủ scope (đóng góp của Lê Vân Phi + Reviewer)

- **Các bẫy Pose 17 đã phòng tránh trong bản cuối:** (1) phân biệt chặt quy ước ID 1–17 theo hướng ảnh (chẵn = phải ảnh, lẻ = trái ảnh, không dùng COCO 0-based hay giải phẫu); (2) điểm ngoài khung luôn đặt `outside=1`, không đặt tọa độ giả `(0, 0)` ở `visible`; (3) chỉ dùng `occluded` khi còn căn cứ ước lượng trong ±20 px; (4) mọi skeleton bản cuối đều khớp 1-1 với box `person` cùng `(image, seat)`.
- **Hai ca Pose chưa đủ `IN_SCOPE` (có bằng chứng trực quan, không xóa box OMS):**
  1. **`d22_wa05.jpg` (`ccd364e53932983f-b2`, trẻ sơ sinh tại `S3`) — `OUT_OF_SCOPE`:** Dưới ánh sáng gốc và cả khi tăng sáng tối đa (`gain 8×`), vùng đầu trẻ (ID 1–5) và thân trên chìm hoàn toàn trong bóng đen đặc, không có bất kỳ mốc đầu quan sát được nào. Giữ `0` skeleton trong `exports/after/pose.xml` (vẫn giữ thẻ `<image name="d22_wa05.jpg">`) và giữ đầy đủ box `person` + `child_seat` trong `exports/after/oms.xml`.
  2. **`d22_wa09.jpg` (`bfbfd55b1e3ce714-p1`, người lớn nghiêng phải tại `S5`) — `UNCERTAIN_SCOPE` (`R_SCOPE`):** Sau khi đưa điểm `11` (`y = 640.86`) về `outside=1`, skeleton còn bằng chứng đầu (tai trái ID `5` `visible` tại `(930, 375)`) nhưng chỉ có **5/17 điểm `visible`** (`5, 7, 9, 12, 13` < ngưỡng `6`) và 1 điểm `occluded` (`6`). Giữ skeleton kèm cờ `R_SCOPE` hợp lệ và giữ nguyên box OMS.

---

## QC và quyết định bàn giao

- **Bằng chứng QC đầy đủ:**
  - Phiếu QC 4: [`qc/qc_form.csv`](../../qc/qc_form.csv) — **8/8 mục đạt `yes`**, đối chiếu đủ `20` person (`12` adult, `8` child đều bật `can_review=true`), `15` child_seat (`8` có trẻ + `7` trống), `6` item (cạnh ngắn ≥ `183.9 px`), `9` skeleton trên `8` ảnh pose.
  - Nhật ký rà soát & phân xử: [`qc/review_log.csv`](../../qc/review_log.csv) — **17 dòng** (`12` `fixed`, `5` `confirmed`, `0` `open`), giải trình đầy đủ mọi flag của `before`/`after` và toàn bộ bất đồng lượt 1 vs lượt 2.
  - Kết quả checker tự động trên bản cuối: **`0` ERROR**, `9` REVIEW hợp lệ (`8` `R_PENDING` tương ứng đúng `8/8` box `child` xác nhận và `1` `R_SCOPE` của ca `UNCERTAIN_SCOPE` trên `d22_wa09.jpg`), đã qua `python -m oms_lab verify-submission`.
- **Đề xuất quyết định bàn giao:** **`Release`** *(cho hồ sơ nộp của nhóm sau vòng sửa `after`)*.
  - **Căn cứ:** Toàn bộ lỗi cấu trúc (`E_POSE_GEOM`), lỗi nghiêm trọng từng xuất hiện ở lượt `before` (nhầm trẻ thành `item` ở `wa05`, nhầm `seat` ở `wa02`, nhầm `age` & trùng skeleton ở `wa03`, tắt `can_review` ở `wa08`, lệch `belt` ở `wa12`) đều đã được sửa triệt để và kiểm chứng trực quan 20/20 ảnh; bản đối chiếu độc lập đạt `14/14` box khớp với `mean_iou = 0.9646`; phiếu QC 4 hoàn thiện 8/8 mục và không còn lỗi chưa phân xử.
  - **Lưu ý phạm vi:** Theo [`RUBRIC.md`](../../RUBRIC.md), quyết định `Release` ở báo cáo nhóm là đề xuất dựa trên kiểm tra nội bộ và đối chiếu độc lập; Coach sẽ tính tỷ lệ lỗi `n_bad/n` cuối cùng trên gold riêng của ca `class-a` (không chấm tự động `belt` và `real_child_support=0`).

---

## Phân công và lệnh chạy lại

- **Danh sách thành viên & phân công:** xem [`TEAM.md`](../../TEAM.md).
- **Báo cáo cá nhân (5/5 thành viên):**
  - [`report/team/2A202603089_NguyenMinhHieu.md`](2A202603089_NguyenMinhHieu.md)
  - [`report/team/2A202603185_LeVanPhi.md`](2A202603185_LeVanPhi.md)
  - [`report/team/2A202603066_LeDucTuong.md`](2A202603066_LeDucTuong.md)
  - [`report/team/2A202603099_NguyenTrongBinh.md`](2A202603099_NguyenTrongBinh.md)
  - [`report/team/2A202603174_NguyenHoangDieu.md`](2A202603174_NguyenHoangDieu.md)
- **Công cụ Bonus & thực nghiệm trên `class-a`:** [`src/oms_bonus_qc/README.md`](../../src/oms_bonus_qc/README.md) — bộ checker mở rộng `X_*` (8 luật kiểm tra chéo seat band, tuổi, pose-OMS, đảo L/R, vùng tối) + module đo IAA lượt 1 vs lượt 2 + 6 bộ unit test (`pytest` 100% pass).

### Lệnh chạy lại từ gốc repo (sau khi kích hoạt `.venv` và giải nén `class-a-student` ngoài fork)

```powershell
# 1. Kiểm tra môi trường & cài gói ca sáng class-a
python -m pytest -q
python -m oms_lab preflight --config config/lab.yaml
python -m oms_lab install-pack --pack "../class-a-student"

# 2. Chuẩn hóa & kiểm tra prelabel, lượt before và lượt after
python -m oms_lab normalize --input data/prelabels/work_noisy.xml --manifest work/images.jsonl --out work/noisy
python -m oms_lab check --input work/noisy --out reports/noisy --config config/lab.yaml

python -m oms_lab normalize --input exports/before --manifest work/images.jsonl --out work/before
python -m oms_lab check --input work/before --out reports/before --config config/lab.yaml

python -m oms_lab normalize --input exports/after --manifest work/images.jsonl --out work/after
python -m oms_lab check --input work/after --out reports/after --config config/lab.yaml --fail-on-confirmed-errors
python -m oms_lab compare --before reports/before --after reports/after --out reports/compare
python -m oms_lab report --input reports/after --out reports/qc4.html

# 3. Chạy công cụ Bonus (extended cross-checker + unit tests)
python -m pytest -q src/oms_bonus_qc/test_bonus_qc.py
python -m src.oms_bonus_qc check --input work/before --out reports/x_before_geom --config config/lab.yaml --manifest qc/pack_manifest.jsonl
python -m src.oms_bonus_qc check --input work/after  --out reports/x_after       --config config/lab.yaml --manifest qc/pack_manifest.jsonl --images-dir data/images --luma-threshold 10.0

# 4. Làm sạch metadata & xác thực hồ sơ trước khi commit/tag
python -m oms_lab strip-metadata
python -m oms_lab verify-submission
```

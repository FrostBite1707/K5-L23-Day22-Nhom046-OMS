# Báo cáo cá nhân Day 22 OMS

- **Họ và tên:** Nguyễn Hoàng Diệu
- **MSSV:** 2A202603174
- **Nhóm:** Nhóm 046 (`class-a`)
- **Vai trò:** Người E (Reviewer & Team Lead)

## Phần việc phụ trách

1. **Thiết lập môi trường & quản trị dữ liệu (`class-a`):**
   - Tạo `.venv` (Python 3.12), chạy bộ kiểm thử starter (`33/33` pass), `oms_lab preflight` (`OFFLINE_READY`) và cài gói `class-a-student` (`install-pack`) để xác thực SHA-256 của 20 ảnh `d22_wa01.jpg`–`d22_wa20.jpg` và sinh `qc/pack_manifest.jsonl`, `work/images.jsonl`.
   - Đối chiếu seat map `config/seat_maps/zoe_rear.json` (`S1/S2 not_present`; `S3/S4/S5 observable`) và quy định giấy phép SVIRO CC BY-NC-SA 4.0.
2. **Tổng hợp lượt `before`, soi trực quan 20/20 ảnh và phân xử lượt 1 vs lượt 2:**
   - Gom 3 phần OMS (Hiếu `w01–05`, Phi `w06–10`, Tường `w11–20`) và 2 phần Pose (Hiếu `w01/03/04/05`, Phi `w08/09/13/20`) vào `exports/before/{oms,pose}.xml`, chạy `oms_lab normalize` & `check` (`1 ERROR`, `8 REVIEW`).
   - Dựng ảnh đối chiếu tăng sáng (`gamma=0.45` và zoom 2× vùng tối) cho toàn bộ 20 ảnh OMS và 8 ảnh Pose, đối chiếu độc lập với 2 file của Nguyễn Trọng Bình (`w08, w11, w13, w15, w17` OMS; `w08, w13, w20` Pose), chốt `exports/after/{oms,pose}.xml` đạt `0 ERROR`.
3. **Lập hồ sơ QC, báo cáo nhóm và kiểm soát bàn giao:**
   - Hoàn thiện `qc/qc_form.csv` (8/8 mục `yes`), `qc/review_log.csv` (17 dòng bằng chứng), `TEAM.md` và `report/team/group_report.md`.
   - Chạy `strip-metadata` và `verify-submission` trước khi gắn tag nộp `day22-submission`.
4. **Phát triển công cụ Bonus trong `src/oms_bonus_qc/`:**
   - Xây dựng bộ checker mở rộng chỉ đọc (`X_*`: 8 luật kiểm tra chéo seat band, tuổi, liên kết Pose–OMS, đảo trái/phải, vùng ảnh tối) và module đo IAA (`iaa.py`) kèm 6 bộ unit test (`pytest` 100% pass) và báo cáo thực nghiệm trên `class-a`.

## Đóng góp và kiểm chéo

- **Kiểm chéo toàn bộ bài làm của 4 thành viên (A, B, C, D):**
  - **Người A (Hiếu):** phát hiện và sửa 3 lỗi nặng checker nền không tự bắt — `d22_wa02.jpg` gán nhầm `seat=S3` cho người ngồi `S5`; `d22_wa03.jpg` gán nhầm người lớn áo đỏ đô `S5` thành `age=child` và bị trùng 3 skeleton cùng `seat=S3`; đặc biệt **cứu lỗi Rework ở `d22_wa05.jpg`** khi vùng tối S3 bị gán nhầm trẻ sơ sinh thành `item` và bỏ sót `child_seat`.
  - **Người B (Phi):** sửa lỗi chặn nộp `E_POSE_GEOM` trên `d22_wa09.jpg` (điểm `11` tại `y=640.86` đưa về `outside=1` → ghi nhận hợp lệ `R_SCOPE` `UNCERTAIN_SCOPE`), bật lại `can_review=true` trên `d22_wa08.jpg` S3 (`R_CHILD_REVIEW_FLAG`), và đối chiếu Pose `w08/w13/w20` với Bình.
  - **Người C (Tường):** rà soát 10 ảnh sửa prelabel `w11–20`, đồng bộ `d22_wa12.jpg` S3 sang `belt=unknown` khớp ảnh tối và báo cáo lỗi prelabel, chuẩn hóa thống nhất cờ `occluded=1` cho các box cắt biên ảnh.
  - **Người D (Bình):** chạy IAA định lượng (`14/14` box khớp, `mean_iou=0.9646`; Pose `state_acc=86.76%`), tiếp thu các điểm chấm chính xác hơn của Bình ở `d22_wa08.jpg` (tay trái `9/11` trẻ S3, hông phải `12` và vai `6/7` người lớn S5) và `d22_wa20.jpg` (cổ tay phải `10`), đồng thời phát hiện Bình quên đổi `seat=S5` trên `pose_binh.xml`.
- **Ca tiêu biểu đã giải quyết:** `d22_wa05.jpg` — dùng kiểm tra độ sáng vùng tối (`mean_luma(S3) = 8.3`) kết hợp tăng gamma/gain để xác định rõ ghế sơ sinh (`[0, 360, 387, 639]`, khớp hình học `d22_wa18.jpg` S3) và trẻ sơ sinh nằm bên trong (`[160, 378, 342, 595]`, `age=child`, `belt=unknown`, `can_review=true`), đồng thời xác nhận vùng đầu chìm bóng tối hoàn toàn nên giữ 0 skeleton (`OUT_OF_SCOPE`) mà không xóa box OMS.

## Bằng chứng

- **Bản nộp & kiểm tra:** `exports/before/{oms,pose}.xml`, `exports/after/{oms,pose}.xml`, `qc/pack_manifest.jsonl`, `qc/qc_form.csv`, `qc/review_log.csv`.
- **Mã annotation tiêu biểu trong `qc/review_log.csv`:** `3b9f1166138f40e0-b1` (`d22_wa02.jpg`), `9a8d59567e9aa209-b1` (`d22_wa03.jpg`), `ccd364e53932983f-b1/-b2` (`d22_wa05.jpg`), `2e0451039b057f52-b2` (`d22_wa08.jpg`), `bfbfd55b1e3ce714-p1` (`d22_wa09.jpg`), `aa8c7f45444d6f79-b1` (`d22_wa12.jpg`).
- **Công cụ Bonus & báo cáo:** `src/oms_bonus_qc/` (`checker.py`, `iaa.py`, `test_bonus_qc.py`, `README.md`), `TEAM.md`, `report/team/group_report.md`.

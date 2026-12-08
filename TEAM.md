# Nhóm Day 22 OMS

## Thông tin nhóm

- **Tên nhóm:** Nhóm 046
- **Level và ca:** K5 L2–L3 · Ca sáng (`class-a`)
- **Mã gói đề:** `class-a-student` (`d22_wa01.jpg`–`d22_wa20.jpg`, `qc/pack_manifest.jsonl`)
- **URL fork:** https://github.com/FrostBite1707/K5-L23-Day22-Nhom046-OMS

## Thành viên

| STT | Họ tên | MSSV | Vai trò và phần việc |
|---:|---|---|---|
| 1 | Nguyễn Minh Hiếu | 2A202603089 | Người A (Annotator 1) — Calibration; gán mới OMS 5 ảnh trống (`w01`–`w05`); gán Pose 17 4 ảnh (`w01`, `w03`, `w04`, `w05`) |
| 2 | Lê Vân Phi | 2A202603185 | Người B (Annotator 2) — Calibration; gán mới OMS 5 ảnh trống (`w06`–`w10`); gán Pose 17 4 ảnh (`w08`, `w09`, `w13`, `w20`); tổng hợp lỗi thường gặp & ca khó Pose 17 |
| 3 | Lê Đức Tường | 2A202603066 | Người C (Annotator 3) — Calibration; rà soát và sửa prelabel `work_noisy.xml` trên 10 ảnh OMS (`w11`–`w20`); tổng hợp phân loại lỗi prelabel |
| 4 | Nguyễn Trọng Bình | 2A202603099 | Người D (Independent Annotator) — Calibration; gán độc lập lần hai 5 ảnh OMS (`w08`, `w11`, `w13`, `w15`, `w17`) và 3 ảnh Pose 17 (`w08`, `w13`, `w20`) |
| 5 | Nguyễn Hoàng Diệu | 2A202603174 | Người E (Reviewer & Team Lead) — Cài gói `class-a`, kiểm seat map, gom `exports/before`, đối chiếu lượt 1 vs lượt 2 và soi trực quan 20 ảnh để chốt `exports/after`, lập `qc/qc_form.csv` & `qc/review_log.csv`, xây công cụ Bonus `src/oms_bonus_qc`, tổng hợp báo cáo nhóm, chạy `strip-metadata` & `verify-submission` |

Giữ các cột của bảng để lệnh tự kiểm đối chiếu MSSV. Nhóm 4 người để trống hàng số 5. Mỗi thành viên nộp một [báo cáo cá nhân](report/team/MSSV_HoTen.md). Trưởng nhóm kiểm danh sách thành viên, báo cáo và tag trước khi nộp.

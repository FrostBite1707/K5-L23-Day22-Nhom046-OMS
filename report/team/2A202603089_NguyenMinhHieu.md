# Báo cáo cá nhân Day 22 OMS

- **Họ tên:** Nguyễn Minh Hiếu (`NguyenMinhHieu`)
- **MSSV:** 2A202603089
- **Nhóm:** Nhóm 046 (`class-a`)
- **Vai trò:** Người A (Annotator 1 — OMS `w01`–`w05`, Pose 17 `w01`, `w03`, `w04`, `w05`)

## Phần việc phụ trách

- **Cài đặt môi trường & dữ liệu:** Tạo fork công khai của nhóm (`K5-L23-Day22-Nhom046-OMS`), cài `.venv`, dependencies, kiểm tra `preflight` (`OFFLINE_READY`), giải nén và cài gói ảnh ca sáng `class-a` (`install-pack`), chạy thử `normalize` và `check` trên `data/prelabels/work_noisy.xml`.
- **Gán nhãn OMS (Task OMS, 5 ảnh trống):** Vẽ box `person`, `child_seat`, `item` kèm đầy đủ thuộc tính (`seat`, `age`, `belt`, `can_review`, `occluded`) trên `d22_wa01.jpg`, `d22_wa02.jpg`, `d22_wa03.jpg`, `d22_wa04.jpg`, `d22_wa05.jpg`.
- **Gán nhãn Pose 17 điểm (Task Pose, 4 ảnh):** Gán skeleton 17 điểm (theo quy ước ID 1–17 trái/phải ảnh và thuộc tính `seat` khớp box OMS) trên `d22_wa01.jpg`, `d22_wa03.jpg`, `d22_wa04.jpg`, `d22_wa05.jpg`.

## Đóng góp và kiểm chéo

- **Tự kiểm trước bàn giao:** Tự chạy `oms_lab normalize` và `oms_lab check` trên bộ XML xuất từ CVAT (`oms.xml`, `pose.xml`) trước khi đẩy lên thư mục `before/` của nhóm; bật `can_review=true` cho các box `age=child` sau khi gặp cờ `R_CHILD_REVIEW_FLAG` (đạt `n_error=0` trên lượt kiểm cấu trúc riêng).
- **Phối hợp sửa lỗi sau review của Người E (Diệu) cho bản `exports/after/`:**
  - `d22_wa02.jpg` (`3b9f1166138f40e0-b1`): sửa `seat` từ `S3` sang `S5` cho người ngồi bên phải ảnh (`x = 508.4..948.7`).
  - `d22_wa03.jpg` (`9a8d59567e9aa209-b1`, `-p1..-p3`): sửa `age=child` → `adult` (`can_review=false`) cho người lớn áo đỏ đô ở `S5`; xóa skeleton trùng lệch `p1`, sửa `seat=S5` cho skeleton chính xác `p3` và tinh chỉnh khớp `4, 7` trên skeleton `S3`.
  - `d22_wa05.jpg` (`ccd364e53932983f-b1/-b2`): sau khi Reviewer tăng gamma/gain trên vùng tối `S3`, xác nhận đối tượng từng gán `item` thực chất là trẻ sơ sinh nằm trong ghế sơ sinh → thay bằng `child_seat` (`S3`) và `person` (`age=child`, `belt=unknown`, `can_review=true`), đồng thời xác nhận trẻ ở vùng tối không có mốc đầu (`OUT_OF_SCOPE`, giữ 0 skeleton).

## Bằng chứng

- **Ảnh phụ trách:** `d22_wa01.jpg`–`d22_wa05.jpg` (OMS); `d22_wa01.jpg`, `d22_wa03.jpg`, `d22_wa04.jpg`, `d22_wa05.jpg` (Pose 17).
- **Tệp & dòng log đối chiếu:** `exports/before/{oms,pose}.xml`, `exports/after/{oms,pose}.xml`, `qc/review_log.csv` (`3b9f1166138f40e0-b1`, `9a8d59567e9aa209-b1`, `7fceb871ac636a18-b2`, `ccd364e53932983f-b1/-b2`) và `report/team/group_report.md`.

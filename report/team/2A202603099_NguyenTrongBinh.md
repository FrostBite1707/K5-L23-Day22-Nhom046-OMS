# Báo cáo cá nhân Day 22 OMS

- **Họ và tên:** Nguyễn Trọng Bình
- **MSSV:** 2A202603099
- **Nhóm:** Nhóm 046
- **Vai trò:** Independent Annotator (Gán độc lập lần 2)

## Phần việc phụ trách

1. **Calibration (4 ảnh `d22_c01.jpg`–`d22_c04.jpg`):**
   - Tham gia thống nhất quy ước gán nhãn với cả nhóm theo `config/seat_maps/zoe_rear.json` (`S1`, `S2` là `not_present`; `S3`, `S4`, `S5` là `observable` xác định theo vị trí hông) và `docs/GUIDELINE.md`.
2. **Gán độc lập OMS (5 ảnh — bộ `d22_wa`):**
   - Phạm vi ảnh: `d22_wa08.jpg`, `d22_wa11.jpg`, `d22_wa13.jpg`, `d22_wa15.jpg`, `d22_wa17.jpg`.
   - Thực hiện trên task CVAT riêng, vẽ mới từ ảnh thật theo schema `config/cvat_oms_labels.json` (không xem XML/nhãn của các thành viên A, B, C và không chép lỗi từ `data/prelabels/work_noisy.xml`).
   - Gán đầy đủ các lớp `person` (`seat`, `age`, `belt`, `can_review`), `child_seat` (bao gồm ghế trẻ trống), `item` (`seat`/`floor`/`other`, loại trừ bộ phận cố định của xe) và cờ `occluded`.
3. **Gán độc lập Pose 17 (3 ảnh — bộ `d22_wa`):**
   - Phạm vi ảnh: `d22_wa08.jpg`, `d22_wa13.jpg`, `d22_wa20.jpg`.
   - Thực hiện trên task CVAT riêng theo schema `config/cvat_pose_labels.json`: gắn skeleton 17 điểm (ID 1–17 theo trái/phải của ảnh) cho từng `person` đủ điều kiện scope, gán đúng thuộc tính `seat` khớp với box `person`, phân biệt rõ trạng thái `visible`, `occluded` và `outside`.
4. **Export bàn giao lần 2:**
   - Lưu và xuất hai file XML định dạng `CVAT for images 1.1` (tắt `Save images`) cho phần OMS độc lập và Pose độc lập, bàn giao cho Thành viên số 5 (Reviewer & Team Lead) để đối chiếu.

## Đóng góp và kiểm chéo

- **Kiểm chéo độc lập (Inter-annotator check):**
  - Cung cấp bản gán độc lập giúp Thành viên số 5 đối chiếu chéo với phần gán lần 1 của Thành viên số 2 (ảnh `d22_wa08.jpg` ở OMS; `d22_wa08.jpg`, `d22_wa13.jpg`, `d22_wa20.jpg` ở Pose) và Thành viên số 3 (các ảnh sửa prelabel `d22_wa11.jpg`, `d22_wa13.jpg`, `d22_wa15.jpg`, `d22_wa17.jpg` ở OMS).
  - Rà soát các lỗi phổ biến trong quá trình gán: tránh gán nhầm ghế `S1`/`S2`, bật `can_review=true` cho các trường hợp `age=child`, giữ `belt=unknown` khi dây an toàn bị che khuất thay vì suy đoán `fastened`, và đảm bảo các điểm ngoài khung ở Pose đặt trạng thái `outside`.
- **Ca cụ thể đã giải quyết khi đối chiếu:**
  - *(Bổ sung sau khi đối chiếu với Thành viên số 5: ghi rõ 1 ảnh trong tập `d22_wa08`, `d22_wa11`, `d22_wa13`, `d22_wa15`, `d22_wa17`, `d22_wa20` có điểm khác biệt giữa 2 lượt gán về box/`seat`/`age`/`belt`/keypoint và lý do chốt đáp án cuối theo guideline).*

## Bằng chứng

- **Ảnh OMS đã gán độc lập:** `d22_wa08.jpg`, `d22_wa11.jpg`, `d22_wa13.jpg`, `d22_wa15.jpg`, `d22_wa17.jpg`
- **Ảnh Pose 17 đã gán độc lập:** `d22_wa08.jpg`, `d22_wa13.jpg`, `d22_wa20.jpg`
- **Tài liệu & cấu hình đối chiếu:** `docs/GUIDELINE.md`, `config/seat_maps/zoe_rear.json`, `config/cvat_oms_labels.json`, `config/cvat_pose_labels.json`
- **Hồ sơ tổng hợp của nhóm (do Thành viên 5 tổng hợp):** `exports/before/oms.xml`, `exports/before/pose.xml`, `exports/after/oms.xml`, `exports/after/pose.xml`, `qc/qc_form.csv`, `qc/review_log.csv`, `report/team/group_report.md`
- **Mã annotation / dòng log cụ thể:** *(Bổ sung ID shape/skeleton hoặc dòng trong `qc/review_log.csv` sau khi đối chiếu chốt bản `after`)*

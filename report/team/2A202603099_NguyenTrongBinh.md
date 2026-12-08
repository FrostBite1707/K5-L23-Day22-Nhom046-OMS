# Báo cáo cá nhân Day 22 OMS

- **Họ và tên:** Nguyễn Trọng Bình
- **MSSV:** 2A202603099
- **Nhóm:** Nhóm 046 (`class-a`)
- **Vai trò:** Người D — Independent Annotator (Gán độc lập lần 2)

## Phần việc phụ trách

1. **Calibration (4 ảnh `d22_c01.jpg`–`d22_c04.jpg`):**
   - Tham gia thống nhất quy ước gán nhãn với cả nhóm theo `config/seat_maps/zoe_rear.json` (`S1`, `S2` là `not_present`; `S3`, `S4`, `S5` là `observable` xác định theo vị trí hông) và `docs/GUIDELINE.md`.
2. **Gán độc lập OMS (5 ảnh — bộ `d22_wa`):**
   - Phạm vi ảnh: `d22_wa08.jpg`, `d22_wa11.jpg`, `d22_wa13.jpg`, `d22_wa15.jpg`, `d22_wa17.jpg`.
   - Thực hiện trên task CVAT riêng, vẽ mới hoàn toàn từ ảnh thật theo schema `config/cvat_oms_labels.json` (không xem XML/nhãn của A, B, C và không chép lỗi từ `data/prelabels/work_noisy.xml`), đạt `14` box (`0 ERROR`).
3. **Gán độc lập Pose 17 (3 ảnh — bộ `d22_wa`):**
   - Phạm vi ảnh: `d22_wa08.jpg`, `d22_wa13.jpg`, `d22_wa20.jpg` (`4` skeleton `IN_SCOPE`, `0 ERROR`).
   - Thực hiện trên task CVAT riêng theo schema `config/cvat_pose_labels.json` (ID 1–17 theo trái/phải ảnh, phân biệt `visible`, `occluded`, `outside`).
4. **Export bàn giao lần 2:**
   - Xuất hai file XML định dạng `CVAT for images 1.1` (tắt `Save images`) cho phần OMS độc lập và Pose độc lập, bàn giao cho Người E (Reviewer & Team Lead) để đo IAA và phân xử.

## Đóng góp và kiểm chéo

- **Kiểm chéo độc lập (Inter-annotator check với Người B, C và Người E):**
  - **OMS (`5` ảnh overlap, `14/14` box khớp, `0` thiếu, `0` thừa):** đạt `mean_iou = 0.9646`, đồng thuận **100%** về `label`, `seat`, `age` và `belt`. Bản gán độc lập giúp phát hiện ngay `d22_wa08.jpg` S3 bị quên bật `can_review=true` (`R_CHILD_REVIEW_FLAG` ở lượt 1) và làm rõ khác biệt quy ước cờ `occluded` (`42.9%`) trên các box chạm biên ảnh ở `w11, w13, w15, w17` để Reviewer chuẩn hóa đồng nhất `occluded=1` theo `D1_annotated.xml`.
  - **Pose 17 (`3` ảnh overlap, `4/4` skeleton ghép theo tâm khớp):** đạt `state_accuracy = 86.76%`, `visible_pck_5px = 67.92%`, `occluded_pck_20px = 100%`. Đồng thời qua đối chiếu Reviewer phát hiện ở bản nháp `pose_binh.xml` còn sót 2 thuộc tính `seat` mặc định `S3` trên người `S5` (`w08`, `w20`) — đã lưu ý rút kinh nghiệm và không đưa lỗi này vào `exports/after/`.
- **Ca cụ thể đã giải quyết khi đối chiếu:**
  - Trên **`d22_wa08.jpg` (`2e0451039b057f52`)**, bản độc lập của Bình (1) bắt được lỗi thiếu `can_review=true` trên trẻ S3, (2) phát hiện cánh tay trái chống cằm của trẻ S3 (`khuỷu 9`, `cổ tay 11`) cùng vị trí vai `7` và cổ chân `16` bị thiếu/lệch ở lượt 1 → Reviewer chọn bản Pose S3 của Bình cho `exports/after/pose.xml`, và (3) bổ sung khớp hông phải `12` (`visible`) cùng tâm vai `6, 7` cho người lớn S5 (giữ `seat=S5` và gối `14/15` `outside`). Ngoài ra trên `d22_wa20.jpg` S5, tọa độ cổ tay phải `10` của Bình được dùng để tinh chỉnh điểm `10` về `(737.0, 394.5)`.

## Bằng chứng

- **Ảnh OMS đã gán độc lập:** `d22_wa08.jpg`, `d22_wa11.jpg`, `d22_wa13.jpg`, `d22_wa15.jpg`, `d22_wa17.jpg` (`14/14` khớp lượt 1, `mean_iou = 0.9646`).
- **Ảnh Pose 17 đã gán độc lập:** `d22_wa08.jpg`, `d22_wa13.jpg`, `d22_wa20.jpg` (`4/4` skeleton đối chiếu).
- **Hồ sơ tổng hợp & dòng log cụ thể:** `exports/before/{oms,pose}.xml`, `exports/after/{oms,pose}.xml`, `qc/qc_form.csv`, `qc/review_log.csv` (các dòng `d22_wa08.jpg`, `d22_wa11.jpg`, `d22_wa13.jpg`, `d22_wa15.jpg`, `d22_wa17.jpg`, `d22_wa20.jpg`), `report/team/group_report.md` và `src/oms_bonus_qc/README.md`.

# Báo cáo cá nhân Day 22 OMS

- **Họ và tên:** Lê Đức Tường
- **MSSV:** 2A202603066
- **Nhóm:** Nhóm 046 (`class-a`)
- **Vai trò:** Người C (Annotator 3 — Prelabel Fixer `w11`–`w20`)

## Phần việc phụ trách

1. **Calibration (4 ảnh `d22_c01.jpg`–`d22_c04.jpg`):**
   - Tham gia thống nhất quy ước seat map `zoe_rear_v1`, lớp `person`/`child_seat`/`item`, thuộc tính `age`/`belt`/`can_review` và cờ `occluded` cùng cả nhóm.
2. **Sửa prelabel OMS trên 10 ảnh `d22_wa11.jpg`–`d22_wa20.jpg` (từ `data/prelabels/work_noisy.xml`):**
   - Rà soát và sửa toàn bộ 19 box khởi tạo có lỗi cố ý lên 24 box chuẩn (0 `ERROR` sau sửa), gồm:
     - Sửa `E_SEAT_LAYOUT` (`S1` → `S3` ở `d22_wa11.jpg`).
     - Bổ sung thuộc tính `belt` bị thiếu (`E_SCHEMA`) ở `d22_wa12.jpg` và `d22_wa19.jpg`.
     - Xóa box `person` trùng lặp (`R_DUP_SEAT`) tại `S3` trên `d22_wa14.jpg`.
     - Đổi các đồ vật bị gán nhầm thành `person` về lớp `item`: thùng carton (`d22_wa12.jpg` S5), túi xách tối màu (`d22_wa16.jpg` S3), ba lô đỏ (`d22_wa19.jpg` S3).
     - Sửa `age=adult` → `age=child` kèm `can_review=true` cho trẻ ở `d22_wa15.jpg` S5.
     - Vẽ bổ sung các đối tượng bị prelabel bỏ sót: `person` S5 (`d22_wa11.jpg`), `child_seat` S5 (`d22_wa15.jpg`), và 4 box trẻ em ngồi trong `child_seat` (`d22_wa13.jpg`, `d22_wa17.jpg`, `d22_wa18.jpg`, `d22_wa20.jpg`).
     - Cập nhật `belt=not_fastened` cho các ca thấy rõ không cài dây (`d22_wa11.jpg`, `d22_wa14.jpg`, `d22_wa15.jpg`).
3. **Đầu việc bổ sung cho báo cáo nhóm:**
   - Tổng hợp bảng phân loại 7 nhóm lỗi cố ý trong `work_noisy.xml` kèm kết quả trước/sau (`19` box / `3 ERROR` → `24` box / `0 ERROR`) để tích hợp vào `report/team/group_report.md`.

## Đóng góp và kiểm chéo

- **Kiểm chéo độc lập với Người D (Bình) và Reviewer (Diệu) trên 4 ảnh overlap (`w11`, `w13`, `w15`, `w17`):**
  - Toàn bộ `11/11` box trên 4 ảnh overlap đều khớp 100% về lớp, `seat`, `age`, `belt` và `can_review`, với `IoU` đạt `0.964–0.991` (trừ túi xách `d22_wa13.jpg` S5 `IoU = 0.805` đã được Reviewer đối chiếu ảnh và giữ biên prelabel gốc `[577, 312, 821, 524]`).
  - Thống nhất với Reviewer giữ cờ `occluded=1` cho các box bị cắt tại biên khung (`ybr=639`) theo đúng quy ước `D1_annotated.xml`.
- **Ca cụ thể đã giải quyết khi review:** Trên `d22_wa12.jpg` (`aa8c7f45444d6f79-b1`, `person` tại `S3`), báo cáo lỗi prelabel ghi `belt=unknown` do vùng ngực chìm trong bóng tối nhưng file XML lượt 1 còn để `belt=not_fastened`; đã phối hợp với Reviewer cập nhật lại thành `belt=unknown` ở bản `exports/after/oms.xml` cho đúng guideline.

## Bằng chứng

- **Ảnh phụ trách (OMS):** `d22_wa11.jpg`–`d22_wa20.jpg` (`24` box sau sửa, `0 ERROR`, `5` `R_PENDING` hợp lệ của 5 box `child` tại `wa13`, `wa15`, `wa17`, `wa18`, `wa20`).
- **Mã annotation & dòng log liên quan:** `865da63d190cf090` (`wa11`), `aa8c7f45444d6f79-b1` (`wa12`), `a227a59d85cedf62-b1` (`wa13`), `74ee075b719f8332-b3` (`wa15`), `1de5b86e08166adf-b3` (`wa17`), `a9386ad6dd959ee4-b2` (`wa18`), `693a2f20979fcd5f-b3` (`wa20`) trong `qc/review_log.csv` và mục *Phân loại lỗi cố ý `work_noisy.xml`* trong `report/team/group_report.md`.

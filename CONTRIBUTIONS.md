# Phân công đóng góp — Nhóm 12

Dự án bài tập lớn học phần **Tính toán song song (MI4364)** gồm bài riêng K-means song song và bài chung tích vô hướng hai vector.

## Phân công thành viên

| Thành viên | Vai trò | Nội dung phụ trách |
| --- | --- | --- |
| **Phạm Văn Vinh** | Nhóm trưởng | Cài đặt K-means tuần tự và song song bằng C/OpenMP; xây dựng Makefile phục vụ biên dịch dự án; chuẩn bị slide thuyết trình. |
| **Dương Quang Anh** | Thành viên | Cài đặt tích vô hướng; xây dựng các script hỗ trợ dự án; cùng tham gia thiết kế PCAM cho K-means; phân tích kết quả thực nghiệm; biên soạn và hoàn thiện báo cáo. |

## Phạm vi công việc

### Phạm Văn Vinh

- Phụ trách phiên bản K-means tuần tự làm cơ sở đối chiếu.
- Phụ trách phiên bản K-means song song, tổ chức phân phối công việc và tổng hợp kết quả giữa các luồng OpenMP.
- Xây dựng Makefile để biên dịch các chương trình của hai bài toán.
- Phụ trách nội dung và trình bày slide thuyết trình.

Các thành phần tương ứng: `src/sequential/`, `src/parallel/`, `Makefile` và slide thuyết trình.

### Dương Quang Anh

- Phụ trách hai phiên bản tuần tự và song song của bài toán tích vô hướng.
- Phụ trách các script sinh dữ liệu, chạy thực nghiệm và tổng hợp, trực quan hóa kết quả.
- Cùng Phạm Văn Vinh tham gia thiết kế K-means theo PCAM: phân hoạch, giao tiếp, kết hợp và ánh xạ công việc.
- Phân tích kết quả chạy, bao gồm thời gian thực thi, mức tăng tốc và hiệu suất theo các cấu hình khảo sát.
- Phụ trách biên soạn, trình bày và hoàn thiện báo cáo của nhóm.

Các thành phần tương ứng: `src/common_dot_product/`, `scripts/` và toàn bộ báo cáo của nhóm.

## Phối hợp và trách nhiệm

Phân công trên xác định người phụ trách chính của từng phần; thiết kế PCAM K-means là nội dung có sự tham gia của cả hai thành viên. Khi tích hợp, các phần việc cần thống nhất định dạng dữ liệu, giao diện dòng lệnh và các trường kết quả để chương trình C, script thực nghiệm và báo cáo sử dụng cùng quy ước.

Mỗi thành viên chịu trách nhiệm hiểu và giải thích phần việc mình phụ trách. Các hỗ trợ từ AI được ghi riêng trong [AI_USAGE.md](AI_USAGE.md); bảng phân công này mô tả trách nhiệm của thành viên trong dự án.

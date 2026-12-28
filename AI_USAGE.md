# Nhật ký sử dụng AI

## Phạm vi ghi nhận

Mỗi mục lịch sử ghi một prompt hoặc bản tóm tắt của một prompt, cùng kết quả được tiếp nhận, chỉnh sửa và cách kiểm chứng. Những prompt gửi cùng ngày vẫn được ghi thành các mục riêng.

Ngày được trình bày theo định dạng `dd/mm/yyyy`, theo giờ Việt Nam. Các prompt báo cáo dùng ngày trong lịch sử hội thoại. Với các mục phục dựng từ nhật ký và commit, ngày là mốc triển khai được đối chiếu trong dự án; riêng hoạt động rà soát cuối dùng ngày thành viên xác nhận trong nhật ký, không coi đó là thời điểm gửi prompt gốc.

## Lịch sử

### 1. Gợi ý cấu trúc thư mục

- Thời gian: 09/11/2026.
- Người sử dụng: Phạm Văn Vinh.
- Công cụ/mô hình: Gemini.
- Mục đích: Tổ chức mã nguồn và tài liệu để hai thành viên có thể phát triển các phần việc riêng.
- Prompt hoặc tóm tắt prompt: Gợi ý cấu trúc thư mục cho dự án K-means tuần tự và song song bằng C/OpenMP, có hai người thực hiện, kèm dữ liệu, công cụ chạy và báo cáo.
- Kết quả: Đề xuất tách mã tuần tự, mã song song, chức năng dùng chung, dữ liệu, kết quả và tài liệu.
- Phần đã sử dụng: Các thư mục `src/sequential/`, `src/parallel/`, `src/common/`, `scripts/`, `data/`, `results/` và `docs/`.
- Chỉnh sửa của nhóm: Chọn các thư mục phù hợp với bài toán; bổ sung phần tích vô hướng và điều chỉnh tên tệp theo cách triển khai thực tế.
- Kiểm chứng: Đối chiếu cấu trúc thư mục với các tệp nguồn và các đường dẫn được dùng khi biên dịch.
- Tệp và commit liên quan: `acf9363` — cấu trúc dự án; `e81d0fb` — Makefile sử dụng các thư mục nguồn.

### 2. Rà soát script sinh dữ liệu ban đầu

- Thời gian: 15/11/2026.
- Người sử dụng: Dương Quang Anh.
- Công cụ/mô hình: Gemini.
- Mục đích: Kiểm tra script sinh ba loại dữ liệu `blobs`, `uniform`, `varied`, mỗi loại có ba kích cỡ `small`, `medium`, `large`, cùng dữ liệu cho tích vô hướng.
- Prompt hoặc tóm tắt prompt: Kiểm tra script sinh dữ liệu, cách đặt độ lệch chuẩn cho các cụm và định dạng xuất để chương trình C đọc được kích thước bài toán.
- Kết quả: Gợi ý dùng dãy độ lệch chuẩn phù hợp cho `varied`, ghi `N,D,K` ở đầu tệp K-means và ghi độ dài vector ở đầu tệp tích vô hướng.
- Phần đã sử dụng: Cách tạo độ lệch chuẩn và hai định dạng phần đầu tệp.
- Chỉnh sửa của nhóm: Giữ cách đặt tên theo loại dữ liệu và kích cỡ trong giai đoạn này; chọn các đề xuất phù hợp với hàm đọc dữ liệu của dự án.
- Kiểm chứng: Kiểm tra phần đầu tệp và số tọa độ cần đọc; đối chiếu với mã sinh dữ liệu trong commit `399240c`.
- Tệp và commit liên quan: `scripts/generate_data.py`; `399240c`, PR #1.

### 3. Rà soát mã K-means tuần tự

- Thời gian: 19/11/2026.
- Người sử dụng: Phạm Văn Vinh.
- Công cụ/mô hình: Gemini.
- Mục đích: Kiểm tra cú pháp, lựa chọn tâm gần nhất và kiểu dữ liệu khi cấp phát bộ nhớ.
- Prompt hoặc tóm tắt prompt: Kiểm tra tính đúng đắn của `kmeans_seq.c` và `kmeans_seq.h`, giải thích các lỗi và đề xuất cách sửa.
- Kết quả: Chỉ ra tên hàm sao chép phải là `memcpy`, dấu chấm phẩy trong khai báo cấu trúc, giá trị khởi tạo khoảng cách nhỏ nhất phải đủ lớn, kích thước cấp phát phải tương ứng với kiểu phần tử và kích thước xóa mảng phải là số byte của toàn mảng.
- Phần đã sử dụng: Sửa cú pháp, dùng `memcpy`, khởi tạo `min_dist` bằng `INFINITY` và cấp phát mảng `indices` theo `sizeof(size_t)`.
- Chỉnh sửa của nhóm: Dùng `INFINITY` thay cho đề xuất `DBL_MAX`; lỗi kích thước `memset` được xử lý riêng trong đợt sửa lỗi ngày 05/12.
- Kiểm chứng: Đối chiếu các khai báo và thao tác cấp phát trong `6f9fd4a`; kiểm tra rằng điều kiện `curr_dist < min_dist` có thể chọn tâm đầu tiên rồi tiếp tục cập nhật khi gặp tâm gần hơn.
- Tệp và commit liên quan: `src/sequential/kmeans_seq.c`, `src/sequential/kmeans_seq.h`; `6f9fd4a`, PR #3.

### 4. Sửa lỗi truyền sai kích thước cho memset

- Thời gian: 05/12/2026.
- Người sử dụng: Phạm Văn Vinh.
- Công cụ/mô hình: Gemini.
- Mục đích: Khắc phục việc các mảng tổng tọa độ và bộ đếm không được đặt lại đầy đủ giữa các vòng K-means.
- Prompt hoặc tóm tắt prompt: Kiểm tra vì sao chương trình chạy sai dù đã gọi `memset`; xác định đối số kích thước đúng cho `new_centroids` và `counts`.
- Kết quả: Giải thích `sizeof(new_centroids)` và `sizeof(counts)` chỉ trả về kích thước con trỏ, không phải dung lượng vùng nhớ đã cấp phát. Các phần tử còn lại có thể giữ giá trị cũ và làm sai bước tích lũy.
- Phần đã sử dụng: Đổi kích thước xóa thành `k * d * sizeof(double)` cho tổng tọa độ và `k * sizeof(int)` cho bộ đếm. Trong mã hiện tại, số tọa độ được lưu bằng `num_coords`.
- Chỉnh sửa của nhóm: Áp dụng cùng nguyên tắc cho hai phiên bản; đặt thao tác xóa trước lượt gán cụm của mỗi vòng lặp.
- Kiểm chứng: Diff `cea8342` thể hiện trực tiếp hai đối số kích thước được sửa. Đối chiếu số byte xóa với số byte cấp phát và kiểm tra vị trí của hai lệnh trong vòng lặp.
- Tệp và commit liên quan: `src/sequential/kmeans_seq.c`, `src/parallel/kmeans_par.c`; `cea8342`, `bf373f5`, PR #4.

### 5. Viết Makefile

- Thời gian: 06/12/2026.
- Người sử dụng: Phạm Văn Vinh.
- Công cụ/mô hình: ChatGPT/Codex.
- Mục đích: Thống nhất cách biên dịch K-means.
- Prompt hoặc tóm tắt prompt: Viết Makefile theo cấu trúc dự án, dùng GCC/OpenMP và xuất chương trình vào bin/.
- Kết quả: Tạo các đích biên dịch hai phiên bản và khai báo các tệp nguồn dùng chung.
- Phần đã sử dụng: Makefile, đường dẫn header, cờ -fopenmp và liên kết -lm.
- Chỉnh sửa của nhóm: Điều chỉnh tên tệp, thư mục và phần mở rộng theo hệ điều hành.
- Kiểm chứng: Đối chiếu danh sách nguồn với các hàm được gọi và các chương trình đầu ra.
- Tệp và commit liên quan: `Makefile`; `e81d0fb`, PR #5.

### 6. Bổ sung đích biên dịch tích vô hướng

- Thời gian: 06/12/2026.
- Người sử dụng: Phạm Văn Vinh.
- Công cụ/mô hình: ChatGPT/Codex.
- Mục đích: Biên dịch đủ hai bài toán.
- Prompt hoặc tóm tắt prompt: Bổ sung vào Makefile việc biên dịch hai chương trình tích vô hướng.
- Kết quả: Bổ sung đích dot và đưa K-means, tích vô hướng vào đích all.
- Phần đã sử dụng: Các quy tắc tạo bin/dot_seq và bin/dot_par.
- Chỉnh sửa của nhóm: Giữ các tệp I/O và đo thời gian dùng chung.
- Kiểm chứng: Đối chiếu đường dẫn nguồn và hai tệp thực thi tương ứng.
- Tệp và commit liên quan: `Makefile`; `358d9db`, PR #7.

### 7. Viết script chạy tự động

- Thời gian: 06/12/2026.
- Người sử dụng: Dương Quang Anh.
- Công cụ/mô hình: ChatGPT/Codex.
- Mục đích: Giảm thao tác chạy lặp bằng tay.
- Prompt hoặc tóm tắt prompt: Viết script tự động chạy các phiên bản trên dữ liệu thực nghiệm.
- Kết quả: Tổ chức các lệnh gọi chương trình theo cấu hình và đường dẫn kết quả.
- Phần đã sử dụng: Khung script run_experiments.sh.
- Chỉnh sửa của nhóm: Điều chỉnh tên dữ liệu và tham số dòng lệnh theo chương trình.
- Kiểm chứng: Đối chiếu thứ tự tham số trong script với hai hàm main.
- Tệp và commit liên quan: `scripts/run_experiments.sh`; `d7d7cf9`, PR #6.

### 8. Tách phép tính SSE khỏi vòng lặp

- Thời gian: 09/12/2026.
- Người sử dụng: Phạm Văn Vinh.
- Công cụ/mô hình: ChatGPT/Codex.
- Mục đích: Tính hàm mục tiêu cho kết quả cuối.
- Prompt hoặc tóm tắt prompt: Kiểm tra vị trí tính hàm mục tiêu và tách phép tính này khỏi vòng lặp K-means.
- Kết quả: Đề xuất một lượt tính SSE sau quá trình gán cụm và cập nhật tâm.
- Phần đã sử dụng: SSE từ nhãn đã lưu và tâm sau cập nhật cuối.
- Chỉnh sửa của nhóm: Giữ điều kiện dừng theo độ dịch chuyển tâm.
- Kiểm chứng: Đối chiếu phạm vi vòng lặp và các mảng dùng để tính SSE.
- Tệp và commit liên quan: `src/sequential/kmeans_seq.c`, `src/parallel/kmeans_par.c`; `ed68b07`.

### 9. Rà soát logic và giải phóng bộ nhớ

- Thời gian: 14/12/2026.
- Người sử dụng: Phạm Văn Vinh.
- Công cụ/mô hình: ChatGPT/Codex.
- Mục đích: Kiểm tra phép cộng dồn, cấp phát và xử lý lỗi.
- Prompt hoặc tóm tắt prompt: Kiểm tra logic các chương trình K-means và tích vô hướng, rà soát cấp phát–giải phóng và sửa các lỗi được lựa chọn.
- Kết quả: Bổ sung kiểm tra cấp phát, đường thoát khi có lỗi và reduction cho SSE song song.
- Phần đã sử dụng: Giải phóng counts, new_centroids và kết quả khi khởi tạo thất bại; giải phóng dữ liệu trong chương trình chính.
- Chỉnh sửa của nhóm: Giữ quy tắc cụm rỗng và không gán lại nhãn sau cập nhật cuối.
- Kiểm chứng: Rà soát các nhánh trả về và cặp cấp phát–giải phóng trong diff; đối chiếu SSE và số vòng. Đây là kiểm tra mã, không phải phép đo bằng công cụ phát hiện rò rỉ.
- Tệp và commit liên quan: `src/sequential/`, `src/parallel/`, `src/common/io.c`, `src/common_dot_product/`; `695e54b`, PR #8.

### 10. Phân tích những yêu cầu đề tài cần bổ sung

- Thời gian: 15/12/2026.
- Người sử dụng: Phạm Văn Vinh.
- Công cụ/mô hình: ChatGPT/Codex.
- Mục đích: Đối chiếu sản phẩm với yêu cầu bài tập lớn.
- Prompt hoặc tóm tắt prompt: Đọc z.personal_docs/Chu de NHOM 2026-1 v1s.pdf và dự án, chỉ ra yêu cầu còn thiếu, đề xuất cách khắc phục.
- Kết quả: Gợi ý khảo sát riêng N, D, K, số luồng và khởi tạo; chạy năm lần, dùng trung vị và độ phân tán; trình bày PCAM và chất lượng hội tụ.
- Phần đã sử dụng: Danh sách công việc làm cơ sở cho các prompt sửa dữ liệu, benchmark, biểu đồ và báo cáo tiếp theo.
- Chỉnh sửa của nhóm: Chọn phạm vi CPU/OpenMP, K-means là bài riêng và tích vô hướng là bài chung.
- Kiểm chứng: Đối chiếu yêu cầu chung và chủ đề 6 với cấu trúc mã, script và các mục báo cáo.
- Tệp và commit liên quan: `z.personal_docs/Chu de NHOM 2026-1 v1s.pdf`, `scripts/`, `docs/report.tex`; `2fd1cd8`, `4515b20`.

### 11. Chuyển bộ dữ liệu sang khảo sát N, D và K

- Thời gian: 15/12/2026.
- Người sử dụng: Dương Quang Anh.
- Công cụ/mô hình: ChatGPT/Codex.
- Mục đích: Thay cách chia ba loại `blobs`, `uniform`, `varied` với ba kích cỡ bằng bộ dữ liệu cho phép khảo sát từng tham số của K-means.
- Prompt hoặc tóm tắt prompt: Sửa script sinh dữ liệu thành các bộ như cấu hình khảo sát hiện tại; khi thay một tham số thì giữ các tham số còn lại, dùng dữ liệu blobs và giữ định dạng `N,D,K` để chương trình C đọc trực tiếp.
- Kết quả: Sinh bảy tệp từ cùng một mẫu gồm năm cụm Gaussian; dùng `base.csv` có `N=100000`, `D=5`, `K=5` làm mốc chung.
- Phần đã sử dụng:
  - Khảo sát số điểm: `N=10000, 100000, 1000000`, giữ `D=5`, `K=5`.
  - Khảo sát số chiều: `D=2, 5, 10`, giữ `N=100000`, `K=5`.
  - Khảo sát số cụm: `K=3, 5, 10`, giữ nguyên tọa độ của 100000 điểm, năm chiều.
  - Dùng seed sinh dữ liệu 18; lấy tập con theo hàng cho khảo sát `N`, theo cột cho khảo sát `D`; chỉ đổi giá trị `K` ở phần đầu tệp khi khảo sát số cụm.
- Chỉnh sửa của nhóm: Chọn các mức tham số trên, dùng chung tệp mốc để tránh sinh lặp và lưu vào `data/kmeans/sweep/`. Giữ riêng ba kích thước vector cho tích vô hướng.
- Kiểm chứng: Kiểm tra dòng đầu, số hàng, số chiều và sự trùng khớp phần tọa độ của các tệp khảo sát `K`. Hai phiên bản K-means đọc các bộ dữ liệu này trong kịch bản thực nghiệm.
- Tệp và commit liên quan: `scripts/generate_data.py`; `2fd1cd8`, PR #9.

### 12. Hỏi về chiến lược lập lịch trên i7-13620H

- Thời gian: 15/12/2026.
- Người sử dụng: Dương Quang Anh.
- Công cụ/mô hình: ChatGPT/Codex.
- Mục đích: Tìm cách phân phối công việc phù hợp CPU lai.
- Prompt hoặc tóm tắt prompt: Với chip Intel i7-13620H thì có những chiến lược lập lịch nào để song song hóa ổn định, chia chunk thế nào và tại sao?
- Kết quả: Phân tích lịch tĩnh, lịch động và ảnh hưởng tốc độ xử lý khác nhau giữa các luồng.
- Phần đã sử dụng: Cơ sở lựa chọn lịch động cho các vòng theo điểm, lịch tĩnh cho cập nhật tâm.
- Chỉnh sửa của nhóm: Gắn phân tích với máy chạy thực tế, không coi lịch động luôn nhanh hơn.
- Kiểm chứng: Đối chiếu cấu trúc vòng lặp và số nhiệm vụ N, K với cách phân phối công việc.
- Tệp và commit liên quan: `src/parallel/kmeans_par.c`.

### 13. Đo so sánh các phương án lập lịch

- Thời gian: 15/12/2026.
- Người sử dụng: Dương Quang Anh.
- Công cụ/mô hình: ChatGPT/Codex.
- Mục đích: Kiểm chứng lựa chọn lịch bằng thời gian đo.
- Prompt hoặc tóm tắt prompt: So sánh static mặc định, static có chunk và dynamic có chunk ở 8, 12, 16 luồng.
- Kết quả: Phép đo ghi nhận dynamic có lợi ở bộ lớn, static có lợi ở bộ nhỏ.
- Phần đã sử dụng: Kết quả so sánh làm căn cứ chọn cách lập lịch.
- Chỉnh sửa của nhóm: Đối chiếu thêm SSE và số vòng với bản tuần tự.
- Kiểm chứng: Phép thử một triệu điểm, 16 luồng ghi nhận trung vị tổng thời gian 1,382 s với dynamic,416 và 1,494 s với static mặc định; không suy rộng thành tối ưu cho mọi cấu hình.
- Tệp và commit liên quan: `src/parallel/kmeans_par.c`, `results/tong_ket.md`.

### 14. Áp dụng công thức tính chunk

- Thời gian: 16/12/2026.
- Người sử dụng: Phạm Văn Vinh.
- Công cụ/mô hình: ChatGPT/Codex.
- Mục đích: Tính kích thước khối từ dữ liệu và số luồng.
- Prompt hoặc tóm tắt prompt: Áp dụng quy tắc tính chunk theo khoảng 16 KiB tọa độ và số luồng vào chương trình song song.
- Kết quả: Đề xuất giới hạn theo n/(16*p), làm tròn lên bội số 16 và dùng tối thiểu 16 điểm.
- Phần đã sử dụng: `raw_chunk = 16384 / ((size_t)d * sizeof(double))`; kẹp bởi `max_chunk = n / (16 * (size_t)omp_get_max_threads())` khi dương; `chunk_size = raw_chunk < 16 ? 16 : ((raw_chunk + 15) / 16) * 16`.
- Chỉnh sửa của nhóm: Tính một lần trong init_time; dùng dynamic cho gán cụm, SSE và static cho cập nhật tâm.
- Kiểm chứng: Đối chiếu biểu thức với mã; kiểm tra giới hạn nhỏ và bước làm tròn. Quy tắc không bảo đảm khối luôn vừa cache.
- Tệp và commit liên quan: `src/parallel/kmeans_par.c`.

### 15. Cập nhật quy trình chạy benchmark

- Thời gian: 16/12/2026.
- Người sử dụng: Dương Quang Anh.
- Công cụ/mô hình: ChatGPT/Codex.
- Mục đích: Đo các cấu hình theo cùng quy trình.
- Prompt hoặc tóm tắt prompt: Thêm -O3, cập nhật script chạy theo bộ dữ liệu mới, chạy warm-up và năm lượt ghi số liệu cho mỗi cấu hình.
- Kết quả: Kịch bản chạy có một lượt làm nóng, năm lượt ghi CSV và các mức luồng 1, 2, 4, 8, 12, 16.
- Phần đã sử dụng: `scripts/benchmark.py`, tùy chọn tối ưu trong Makefile và OMP_DYNAMIC=FALSE.
- Chỉnh sửa của nhóm: Giữ riêng việc xuất mẫu phân cụm với các lượt đo chính; ghi kết quả qua tệp tạm.
- Kiểm chứng: Đối chiếu 145 dòng K-means và 105 dòng tích vô hướng, năm lượt cho mỗi cấu hình.
- Tệp và commit liên quan: `Makefile`, `scripts/benchmark.py`, `scripts/run_experiments.sh`.

### 16. Viết script sinh biểu đồ

- Thời gian: 16/12/2026.
- Người sử dụng: Dương Quang Anh.
- Công cụ/mô hình: ChatGPT/Codex.
- Mục đích: Vẽ kết quả từ CSV thực nghiệm.
- Prompt hoặc tóm tắt prompt: Viết script biểu đồ cho K-means và tích vô hướng, thể hiện speedup, efficiency, các thành phần thời gian và phân cụm 2D.
- Kết quả: Tạo công cụ đọc CSV và vẽ hình bằng pandas/Matplotlib.
- Phần đã sử dụng: `scripts/plot_results.py` và các ảnh trong plots/.
- Chỉnh sửa của nhóm: Chọn bản tuần tự cùng dữ liệu làm mốc; đặt nhãn và đơn vị theo phạm vi tổng thời gian.
- Kiểm chứng: Kiểm tra speedup_total là tỷ số trung vị total_time và efficiency_total bằng speedup_total chia số luồng.
- Tệp và commit liên quan: `scripts/plot_results.py`, `plots/`.

### 17. Xuất bảng tổng hợp thực nghiệm

- Thời gian: 16/12/2026.
- Người sử dụng: Dương Quang Anh.
- Công cụ/mô hình: ChatGPT/Codex.
- Mục đích: Trình bày số liệu theo từng khảo sát.
- Prompt hoặc tóm tắt prompt: Cập nhật hình và tạo bảng Markdown theo từng kịch bản, ghi trung vị, min–max, Speedup và Efficiency theo tổng thời gian.
- Kết quả: Bảng phân nhóm theo dữ liệu, phiên bản và số luồng.
- Phần đã sử dụng: Bảng trong results/tong_ket.md và phần tổng hợp của plot_results.py.
- Chỉnh sửa của nhóm: Chọn các cột thời gian phù hợp và dùng cùng mốc tuần tự.
- Kiểm chứng: Đối chiếu số lượt đo, trung vị và tỷ số thời gian với CSV.
- Tệp và commit liên quan: `scripts/plot_results.py`, `results/tong_ket.md`.

### 18. Chọn cách so sánh phương pháp khởi tạo

- Thời gian: 16/12/2026.
- Người sử dụng: Dương Quang Anh.
- Công cụ/mô hình: ChatGPT/Codex.
- Mục đích: Xác định tiêu chí so sánh random và K-means++.
- Prompt hoặc tóm tắt prompt: Với phương pháp khởi tạo mới nên trình bày bảng hay biểu đồ, và hiện đang chạy bao nhiêu seed?
- Kết quả: Đề xuất bảng thời gian khởi tạo, tính toán, tổng thời gian, SSE và số vòng qua nhiều seed.
- Phần đã sử dụng: Chế độ so sánh dùng seed 17–26; seed thông thường mặc định 17.
- Chỉnh sửa của nhóm: Chọn các chỉ số theo mục tiêu đánh giá chi phí và chất lượng khởi tạo.
- Kiểm chứng: Đối chiếu tham số --compare-init và vòng lặp seed trong script.
- Tệp và commit liên quan: `scripts/benchmark.py`, `scripts/plot_results.py`; `4515b20`.

### 19. Kiểm tra miền chỉ số chọn tâm ngẫu nhiên

- Thời gian: 16/12/2026.
- Người sử dụng: Phạm Văn Vinh.
- Công cụ/mô hình: ChatGPT/Codex.
- Mục đích: Kiểm tra khả năng chọn mọi dòng dữ liệu.
- Prompt hoặc tóm tắt prompt: Hàm chọn tâm ngẫu nhiên có cho mọi điểm khả năng được chọn không, và làm thế nào để khắc phục?
- Kết quả: Giải thích hạn chế của rand() khi phạm vi lớn hơn RAND_MAX+1 và độ lệch do phép chia dư.
- Phần đã sử dụng: Đề xuất bộ sinh 64-bit cùng lấy mẫu loại bỏ.
- Chỉnh sửa của nhóm: Yêu cầu giữ lựa chọn các chỉ số không lặp.
- Kiểm chứng: Đối chiếu miền giá trị bộ sinh với miền chỉ số cần chọn.
- Tệp và commit liên quan: `src/common/kmeans_init.c`; `3de7179`.

### 20. Cập nhật cách chọn tâm ngẫu nhiên

- Thời gian: 16/12/2026.
- Người sử dụng: Phạm Văn Vinh.
- Công cụ/mô hình: ChatGPT/Codex.
- Mục đích: Áp dụng phương án chọn chỉ số đã thống nhất.
- Prompt hoặc tóm tắt prompt: Cập nhật mã chọn tâm theo phương án vừa giải thích.
- Kết quả: Dùng SplitMix64, lấy mẫu loại bỏ và hoán đổi chỉ số.
- Phần đã sử dụng: Mô-đun khởi tạo dùng chung cho hai phiên bản.
- Chỉnh sửa của nhóm: Giữ random làm mặc định; dùng bộ sinh 64-bit cho lấy mẫu K-means++.
- Kiểm chứng: Biên dịch hai bản K-means, chạy n_10000 với seed 17 và rà soát thao tác hoán đổi.
- Tệp và commit liên quan: `src/common/kmeans_init.c`; `3de7179`, PR #10.

### 21. Viết chương 2

- Thời gian: 22/12/2026.
- Người sử dụng: Dương Quang Anh.
- Công cụ/mô hình: ChatGPT/Codex.
- Mục đích: Hoàn thiện báo cáo theo yêu cầu cụ thể của thành viên.
- Prompt hoặc tóm tắt prompt: Đọc dự án và viết tiếp chương 2 của report trong docs/report.tex.
- Kết quả: Bổ sung bài toán, quy trình K-means, khởi tạo, điều kiện dừng và tiêu chí đánh giá.
- Phần đã sử dụng: Nội dung chương 2.
- Chỉnh sửa của nhóm: Yêu cầu nội dung bám sát chương trình.
- Kiểm chứng: Đối chiếu mã tuần tự, song song và khởi tạo.
- Tệp và commit liên quan: `docs/report.tex`; mã nguồn, CSV, bảng và ảnh tương ứng trong dự án.

### 22. Làm rõ đánh giá qua T_compute

- Thời gian: 22/12/2026.
- Người sử dụng: Dương Quang Anh.
- Công cụ/mô hình: ChatGPT/Codex.
- Mục đích: Hoàn thiện báo cáo theo yêu cầu cụ thể của thành viên.
- Prompt hoặc tóm tắt prompt: Chỗ nào đánh giá hiệu suất qua T_compute?
- Kết quả: Giải thích phạm vi phần tính toán và các khảo sát cần dùng thời gian này.
- Phần đã sử dụng: Phân biệt thời gian tính toán với thời gian tổng.
- Chỉnh sửa của nhóm: Yêu cầu dùng đúng phạm vi đo khi nhận xét.
- Kiểm chứng: Đối chiếu các mốc omp_get_wtime và compute_time.
- Tệp và commit liên quan: `docs/report.tex`; mã nguồn, CSV, bảng và ảnh tương ứng trong dự án.

### 23. Làm rõ đánh giá qua S_compute

- Thời gian: 22/12/2026.
- Người sử dụng: Dương Quang Anh.
- Công cụ/mô hình: ChatGPT/Codex.
- Mục đích: Hoàn thiện báo cáo theo yêu cầu cụ thể của thành viên.
- Prompt hoặc tóm tắt prompt: Những chỗ nào cần đánh giá dựa trên S_compute?
- Kết quả: Giải thích tăng tốc phần tính toán khi khảo sát số luồng và quy mô bài toán.
- Phần đã sử dụng: Công thức và diễn giải S_compute, S_total.
- Chỉnh sửa của nhóm: Yêu cầu phân biệt hai loại tăng tốc.
- Kiểm chứng: Kiểm tra tử và mẫu cùng phạm vi đo, cùng cấu hình dữ liệu.
- Tệp và commit liên quan: `docs/report.tex`; mã nguồn, CSV, bảng và ảnh tương ứng trong dự án.

### 24. Bỏ thảo luận sai số do thứ tự cộng

- Thời gian: 22/12/2026.
- Người sử dụng: Dương Quang Anh.
- Công cụ/mô hình: ChatGPT/Codex.
- Mục đích: Hoàn thiện báo cáo theo yêu cầu cụ thể của thành viên.
- Prompt hoặc tóm tắt prompt: Bỏ qua phần sai số do thứ tự cộng trong song song trong báo cáo.
- Kết quả: Lược bỏ nội dung thảo luận này.
- Phần đã sử dụng: Bản báo cáo sau chỉnh sửa.
- Chỉnh sửa của nhóm: Thành viên giới hạn phạm vi nội dung.
- Kiểm chứng: Rà soát các đoạn liên quan để tránh nhắc lại.
- Tệp và commit liên quan: `docs/report.tex`; mã nguồn, CSV, bảng và ảnh tương ứng trong dự án.

### 25. Bổ sung mã giả K-means++

- Thời gian: 22/12/2026.
- Người sử dụng: Dương Quang Anh.
- Công cụ/mô hình: ChatGPT/Codex.
- Mục đích: Hoàn thiện báo cáo theo yêu cầu cụ thể của thành viên.
- Prompt hoặc tóm tắt prompt: Bổ sung mã giả khởi tạo tâm K-means++ ngắn gọn, dùng biến trong chương trình và có chú thích.
- Kết quả: Thêm thuật toán chọn tâm theo trọng số khoảng cách.
- Phần đã sử dụng: Thuật toán và chú thích trong chương 2.
- Chỉnh sửa của nhóm: Yêu cầu ngắn gọn và liên hệ được với mã.
- Kiểm chứng: Đối chiếu nearest, chosen, total và cập nhật khoảng cách.
- Tệp và commit liên quan: `docs/report.tex`; mã nguồn, CSV, bảng và ảnh tương ứng trong dự án.

### 26. Đưa K-means++ vào môi trường thuật toán

- Thời gian: 22/12/2026.
- Người sử dụng: Dương Quang Anh.
- Công cụ/mô hình: ChatGPT/Codex.
- Mục đích: Hoàn thiện báo cáo theo yêu cầu cụ thể của thành viên.
- Prompt hoặc tóm tắt prompt: Đặt trong môi trường algo; bỏ các dòng dẫn thừa về hàm cài đặt và cách giữ tên biến.
- Kết quả: Định dạng lại bằng môi trường algorithm và bỏ câu dẫn thừa.
- Phần đã sử dụng: Khối thuật toán LaTeX.
- Chỉnh sửa của nhóm: Thành viên chỉ rõ câu cần lược bỏ.
- Kiểm chứng: Kiểm tra cấu trúc môi trường, tiêu đề và tham chiếu thuật toán.
- Tệp và commit liên quan: `docs/report.tex`; mã nguồn, CSV, bảng và ảnh tương ứng trong dự án.

### 27. Diễn giải thuật toán dễ hiểu hơn

- Thời gian: 22/12/2026.
- Người sử dụng: Dương Quang Anh.
- Công cụ/mô hình: ChatGPT/Codex.
- Mục đích: Hoàn thiện báo cáo theo yêu cầu cụ thể của thành viên.
- Prompt hoặc tóm tắt prompt: Thuật toán hiện khó hiểu với người ngoài; không nhất thiết mọi bước đều là mã giả, có thể diễn giải bằng lời.
- Kết quả: Bổ sung lời giải thích ý nghĩa chọn điểm và cập nhật khoảng cách.
- Phần đã sử dụng: Các bước diễn giải và chú thích.
- Chỉnh sửa của nhóm: Ưu tiên người đọc chưa xem mã nguồn.
- Kiểm chứng: Đọc lại trình tự chọn tâm và nhánh tổng trọng số bằng 0.
- Tệp và commit liên quan: `docs/report.tex`; mã nguồn, CSV, bảng và ảnh tương ứng trong dự án.

### 28. Kết hợp công thức với lời giải thích

- Thời gian: 22/12/2026.
- Người sử dụng: Dương Quang Anh.
- Công cụ/mô hình: ChatGPT/Codex.
- Mục đích: Hoàn thiện báo cáo theo yêu cầu cụ thể của thành viên.
- Prompt hoặc tóm tắt prompt: Không hoàn toàn bằng lời; phần có công thức mà nói bằng lời thì khó hiểu.
- Kết quả: Đưa công thức xác suất và cập nhật khoảng cách vào các bước diễn giải.
- Phần đã sử dụng: Cách trình bày kết hợp công thức và lời.
- Chỉnh sửa của nhóm: Giữ công thức ở các thao tác định lượng.
- Kiểm chứng: Đối chiếu xác suất nearest[i]/total và phép lấy min.
- Tệp và commit liên quan: `docs/report.tex`; mã nguồn, CSV, bảng và ảnh tương ứng trong dự án.

### 29. Viết chương 3

- Thời gian: 22/12/2026.
- Người sử dụng: Dương Quang Anh.
- Công cụ/mô hình: ChatGPT/Codex.
- Mục đích: Hoàn thiện báo cáo theo yêu cầu cụ thể của thành viên.
- Prompt hoặc tóm tắt prompt: Viết tiếp chương 3.
- Kết quả: Bổ sung PCAM, thuật toán song song, độ phức tạp và khả năng mở rộng.
- Phần đã sử dụng: Chương thiết kế song song.
- Chỉnh sửa của nhóm: Giữ nội dung thống nhất với chương 2.
- Kiểm chứng: Đối chiếu chỉ thị OpenMP và phụ thuộc dữ liệu giữa các giai đoạn.
- Tệp và commit liên quan: `docs/report.tex`; mã nguồn, CSV, bảng và ảnh tương ứng trong dự án.

### 30. Giải thích lịch động và lịch tĩnh trong PCAM

- Thời gian: 22/12/2026.
- Người sử dụng: Dương Quang Anh.
- Công cụ/mô hình: ChatGPT/Codex.
- Mục đích: Hoàn thiện báo cáo theo yêu cầu cụ thể của thành viên.
- Prompt hoặc tóm tắt prompt: PCAM cần nói rõ tại sao dùng động hoặc tĩnh, tại sao dùng lịch động khi công việc đều nhau; liên hệ CPU lai của máy chạy và dùng đúng biến chương trình.
- Kết quả: Bổ sung lý do cân bằng thời gian trên CPU lai và giảm chi phí lịch ở cập nhật tâm.
- Phần đã sử dụng: Phần Mapping và thuật toán dùng biến thực tế.
- Chỉnh sửa của nhóm: Yêu cầu thông số máy chi tiết ở chương môi trường.
- Kiểm chứng: Đối chiếu dynamic ở gán cụm/SSE, static ở cập nhật và công thức chunk.
- Tệp và commit liên quan: `docs/report.tex`; mã nguồn, CSV, bảng và ảnh tương ứng trong dự án.

### 31. Rút gọn các mục ánh xạ

- Thời gian: 22/12/2026.
- Người sử dụng: Dương Quang Anh.
- Công cụ/mô hình: ChatGPT/Codex.
- Mục đích: Hoàn thiện báo cáo theo yêu cầu cụ thể của thành viên.
- Prompt hoặc tóm tắt prompt: Bỏ hình 3.1; mục 3.1.4.2 không đặt ý chính thành câu hỏi; gộp 3.1.4.3 và 3.1.4.4 vào hai phần trước.
- Kết quả: Bỏ hình và tổ chức lại các ý về ánh xạ.
- Phần đã sử dụng: Bố cục Mapping sau chỉnh sửa.
- Chỉnh sửa của nhóm: Thành viên chỉ định hình và mục cần thay đổi.
- Kiểm chứng: Kiểm tra tiêu đề, tham chiếu và nội dung sau khi gộp.
- Tệp và commit liên quan: `docs/report.tex`; mã nguồn, CSV, bảng và ảnh tương ứng trong dự án.

### 32. Viết chương 4

- Thời gian: 22/12/2026.
- Người sử dụng: Dương Quang Anh.
- Công cụ/mô hình: ChatGPT/Codex.
- Mục đích: Hoàn thiện báo cáo theo yêu cầu cụ thể của thành viên.
- Prompt hoặc tóm tắt prompt: Tiếp tục viết chương 4.
- Kết quả: Bổ sung kiến trúc, tổ chức mã, dữ liệu, môi trường, cách chạy, đo thời gian và kiểm chứng.
- Phần đã sử dụng: Chương cài đặt và kiểm chứng.
- Chỉnh sửa của nhóm: Yêu cầu mô tả cách triển khai thực tế.
- Kiểm chứng: Đối chiếu cấu trúc kết quả, định dạng CSV và tham số main.
- Tệp và commit liên quan: `docs/report.tex`; mã nguồn, CSV, bảng và ảnh tương ứng trong dự án.

### 33. Bỏ diễn giải lịch sử mã khỏi báo cáo

- Thời gian: 23/12/2026.
- Người sử dụng: Dương Quang Anh.
- Công cụ/mô hình: ChatGPT/Codex.
- Mục đích: Hoàn thiện báo cáo theo yêu cầu cụ thể của thành viên.
- Prompt hoặc tóm tắt prompt: Không đề cập những gì đã thay đổi so với phiên bản mã cũ, ví dụ đoạn cuối chương 4.
- Kết quả: Lược bỏ diễn giải về các phiên bản trước.
- Phần đã sử dụng: Nội dung tập trung vào chương trình và kết quả đang báo cáo.
- Chỉnh sửa của nhóm: Thành viên chỉ định phạm vi cần lược bỏ.
- Kiểm chứng: Rà soát các đoạn nhắc lịch sử sửa mã.
- Tệp và commit liên quan: `docs/report.tex`; mã nguồn, CSV, bảng và ảnh tương ứng trong dự án.

### 34. Viết chương 5, nhập hình và bảng

- Thời gian: 23/12/2026.
- Người sử dụng: Dương Quang Anh.
- Công cụ/mô hình: ChatGPT/Codex.
- Mục đích: Hoàn thiện báo cáo theo yêu cầu cụ thể của thành viên.
- Prompt hoặc tóm tắt prompt: Viết tiếp chương 5; sao chép ảnh vào docs/, nhập đầy đủ và xuất bảng tổng hợp có trường phù hợp cho từng khảo sát.
- Kết quả: Bổ sung kết quả K-means, bảng theo từng khảo sát và ảnh biểu đồ.
- Phần đã sử dụng: Chương 5, script tạo bảng, các bảng và ảnh trong docs/.
- Chỉnh sửa của nhóm: Thành viên yêu cầu bảng riêng theo trường hợp.
- Kiểm chứng: Đối chiếu bảng với CSV, tỷ số thời gian và đường dẫn ảnh.
- Tệp và commit liên quan: `docs/report.tex`; mã nguồn, CSV, bảng và ảnh tương ứng trong dự án.

### 35. Hoàn thiện hai chương cuối và phần cuối báo cáo

- Thời gian: 23/12/2026.
- Người sử dụng: Dương Quang Anh.
- Công cụ/mô hình: ChatGPT/Codex.
- Mục đích: Hoàn thiện báo cáo theo yêu cầu cụ thể của thành viên.
- Prompt hoặc tóm tắt prompt: Viết nốt hai chương cuối, tài liệu tham khảo và phụ lục có đường link GitHub dự án.
- Kết quả: Bổ sung tích vô hướng, kết luận, tài liệu tham khảo và phụ lục.
- Phần đã sử dụng: Chương 6, chương 7 và phần cuối báo cáo.
- Chỉnh sửa của nhóm: Yêu cầu phụ lục có liên kết kho mã.
- Kiểm chứng: Đối chiếu kết quả tích vô hướng, hướng dẫn chạy và địa chỉ git remote.
- Tệp và commit liên quan: `docs/report.tex`; mã nguồn, CSV, bảng và ảnh tương ứng trong dự án.

### 36. Ghi nhận prompt rà soát logic báo cáo

- Thời gian: 26/12/2026.
- Người sử dụng: Dương Quang Anh.
- Công cụ/mô hình: ChatGPT/Codex.
- Mục đích: Ghi nhận hoạt động rà soát cuối do thành viên khai báo.
- Prompt hoặc tóm tắt prompt: Rà soát logic toàn bộ báo cáo: đối chiếu thuật toán với mã, công thức với phạm vi đo, bảng với CSV và kết luận với kết quả; sửa các chỗ mâu thuẫn hoặc suy diễn quá mức.
- Kết quả: Nội dung rà soát được thành viên xác nhận khi yêu cầu hoàn thiện nhật ký ngày 26/12/2026.
- Phần đã sử dụng: Các tiêu chí kiểm tra tính nhất quán của báo cáo.
- Chỉnh sửa của nhóm: Yêu cầu tách prompt rà soát thành một mục riêng sau các prompt viết báo cáo.
- Kiểm chứng: Đối chiếu điều kiện dừng, SSE cuối, các phạm vi thời gian và số liệu bảng; không đồng nhất đạt 100 vòng với hội tụ.
- Tệp và commit liên quan: `docs/report.tex`, mã nguồn và CSV thực nghiệm.

### 37. Viết README và trình bày phân công đóng góp

- Thời gian: 27/12/2026.
- Người sử dụng: Phạm Văn Vinh.
- Công cụ/mô hình: ChatGPT/Codex.
- Mục đích: Hoàn thiện tài liệu giới thiệu, hướng dẫn sử dụng và phân công công việc của dự án.
- Prompt hoặc tóm tắt prompt: Viết README cho dự án và cập nhật lượt hỗ trợ này vào AI_USAGE. Viết CONTRIBUTIONS.md theo phân công: Phạm Văn Vinh (nhóm trưởng) phụ trách K-means tuần tự, song song và Makefile; Dương Quang Anh phụ trách tích vô hướng, scripts, cùng thiết kế PCAM K-means và phân tích kết quả chạy; điều chỉnh ngôn từ cho phù hợp.
- Kết quả: Viết README.md với cấu trúc dự án, môi trường, hướng dẫn chạy và đánh giá; tạo CONTRIBUTIONS.md trình bày trách nhiệm từng thành viên.
- Phần đã sử dụng: README.md và CONTRIBUTIONS.md tại thư mục gốc dự án.
- Chỉnh sửa của nhóm: Cung cấp tên, vai trò và phạm vi công việc của từng thành viên làm cơ sở biên soạn.
- Kiểm chứng: Đọc Makefile, chương trình chính C, script Bash, script sinh dữ liệu và benchmark; ghi rõ sự chưa đồng bộ giữa tùy chọn khởi tạo của script và giao diện C hiện tại. Kiểm tra đường dẫn và liên kết tài liệu; chưa chạy lại toàn bộ thực nghiệm trong lượt viết tài liệu.
- Tệp liên quan: README.md, CONTRIBUTIONS.md, AI_USAGE.md.

### 38. Đồng bộ quy trình thực nghiệm và chuẩn bị commit

- Thời gian: 27/12/2026.
- Người sử dụng: Phạm Văn Vinh.
- Công cụ/mô hình: ChatGPT/Codex.
- Mục đích: Chạy đầy đủ các nhóm thực nghiệm bằng một lệnh và chuẩn bị thay đổi để thành viên push.
- Prompt hoặc tóm tắt prompt: Sửa các điểm chưa đồng bộ để một lệnh chạy đầy đủ quy trình từ đầu đến cuối, rồi tạo commit để tôi push.
- Kết quả: Bổ sung mô-đun khởi tạo chung với random và K-means++, đọc tùy chọn phương pháp và seed, bổ sung hai trường vào CSV; chỉnh Makefile cho Windows/Linux, lịch động theo khối và script Bash chạy cả khảo sát chính lẫn so sánh khởi tạo trước khi tổng hợp.
- Phần đã sử dụng: Mã C, Makefile, script thực nghiệm, các kiểm thử và hướng dẫn README.
- Chỉnh sửa của nhóm: Yêu cầu một lệnh chạy đủ quy trình và tự thực hiện thao tác push sau khi nhận commit.
- Kiểm chứng: Biên dịch bốn chương trình với GCC; năm kiểm tra giao diện dòng lệnh và kiểm tra C về khởi tạo đã đạt, gồm tính lặp lại theo seed, chọn chỉ số không trùng, đối chiếu tuần tự–song song và bảo vệ CSV cũ. Chạy các nhóm thực nghiệm từ thư mục trống và kiểm tra đủ 450 lượt đo thuộc 90 cấu hình, sáu biểu đồ cùng các bảng tổng hợp. Bước vẽ được chạy lại sau khi xử lý quyền đọc thư viện trong môi trường kiểm tra tạm; bổ sung kiểm tra nạp thư viện vẽ ở đầu script.
- Tệp liên quan: Makefile, src/common/kmeans_init.c, src/common/kmeans_init.h, src/common/io.c, src/common/io.h, src/sequential/, src/parallel/, scripts/run_experiments.sh, scripts/benchmark.py, scripts/plot_results.py, tests/, README.md, AI_USAGE.md.

### 39. Việt hóa thông báo và đồng bộ báo cáo

- Thời gian: 27/12/2026.
- Người sử dụng: Phạm Văn Vinh.
- Công cụ/mô hình: ChatGPT/Codex.
- Prompt hoặc tóm tắt prompt: Đổi thông báo của mã nguồn sang tiếng Việt, đưa thay đổi vào nhánh full-experiement và tiếp tục sửa báo cáo.
- Kết quả: Việt hóa thông báo lỗi, hướng dẫn sử dụng và tiến độ chạy; giữ nguyên tên tùy chọn, cột CSV và dấu phân cách dữ liệu. Cập nhật chương 4 và phụ lục của báo cáo đang mở để mô tả một lệnh chạy đủ các nhóm khảo sát, cùng cách chạy lại riêng nhóm khởi tạo.
- Kiểm chứng: Biên dịch đủ bốn chương trình; năm kiểm thử giao diện dòng lệnh đạt. Đã gọi công cụ biên dịch báo cáo; bị chặn bởi tệp hình hust.png còn thiếu.
- Tệp liên quan: src/common/, src/sequential/main.c, src/parallel/main.c, src/common_dot_product/, scripts/benchmark.py, scripts/run_experiments.sh, tests/validate_pipeline_results.py, AI_USAGE.md; báo cáo tại Downloads/report.tex được chỉnh tại chỗ ngoài kho mã nguồn.

### 40. Tạo lại nhánh trên main mới nhất

- Thời gian: 27/12/2026.
- Người sử dụng: Phạm Văn Vinh.
- Công cụ/mô hình: ChatGPT/Codex.
- Prompt hoặc tóm tắt prompt: Xóa nhánh cũ, tạo nhánh mới và đưa lại thay đổi vì đang xung đột trên GitHub.
- Kết quả: Tạo codex/full-experiment-v2 từ origin/main, áp dụng lại hai commit và giải quyết phần chồng lấn về khởi tạo, CSV, Makefile. Kịch bản Bash ở thư mục gốc chuyển tiếp tới scripts/run_experiments.sh để dùng cùng quy trình đầy đủ.
- Kiểm chứng: Biên dịch bốn chương trình; năm kiểm thử giao diện dòng lệnh đạt. Xác nhận origin/main là tổ tiên của nhánh mới, không còn tệp xung đột.
- Tệp liên quan: Mã nguồn và tài liệu trong hai commit đã áp dụng lại, run_experiments.sh, AI_USAGE.md.

## Tuyên bố

Nhóm chịu trách nhiệm về tính đúng đắn, bản quyền, số liệu thực nghiệm và mọi nội dung đã nộp. AI được sử dụng để hỗ trợ theo các công việc đã kê khai; thành viên có trách nhiệm hiểu, giải thích và bảo vệ phần mã nguồn, phương pháp thực nghiệm và nội dung báo cáo được tiếp nhận. Các nhận xét về kết quả dựa trên dữ liệu chạy chương trình; nhóm không sử dụng AI để tạo số liệu thực nghiệm hoặc trích dẫn giả.

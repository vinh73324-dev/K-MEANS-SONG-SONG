# K-means song song và tích vô hướng

Bài tập lớn học phần **Tính toán song song (MI4364)** — **Nhóm 12**, Đại học Bách khoa Hà Nội.

Dự án gồm hai bài toán độc lập: K-means là bài riêng của nhóm; tích vô hướng hai vector là bài chung của học phần. Mỗi bài có phiên bản tuần tự bằng C và phiên bản song song sử dụng OpenMP, kèm công cụ sinh dữ liệu, đo thời gian và tổng hợp kết quả.

## Thành viên

| Thành viên | Vai trò, công việc chính |
| --- | --- |
| Phạm Văn Vinh | Nhóm trưởng; K-means tuần tự và song song; Makefile; slide thuyết trình |
| Dương Quang Anh | Tích vô hướng; các script; cùng thiết kế PCAM K-means; phân tích kết quả; báo cáo |

Chi tiết tại [CONTRIBUTIONS.md](CONTRIBUTIONS.md). Việc sử dụng AI được ghi trong [AI_USAGE.md](AI_USAGE.md).

## Cấu trúc dự án

| Đường dẫn | Nội dung |
| --- | --- |
| `src/sequential/` | K-means tuần tự và chương trình chính |
| `src/parallel/` | K-means OpenMP và chương trình chính |
| `src/common/` | Đọc, ghi dữ liệu và đo thời gian |
| `src/common_dot_product/` | Tích vô hướng tuần tự và OpenMP |
| `scripts/generate_data.py` | Sinh dữ liệu cho hai bài toán |
| `scripts/benchmark.py` | Điều khiển các cấu hình và lượt đo |
| `scripts/plot_results.py` | Tổng hợp CSV và vẽ biểu đồ |
| `scripts/run_experiments.sh` | Điều phối biên dịch, benchmark và tổng hợp |
| `Makefile` | Các đích `all`, `kmeans`, `dot`, `clean` |
| `data/`, `bin/`, `results/`, `plots/` | Dữ liệu, tệp thực thi, kết quả và biểu đồ được tạo khi chạy |
| `docs/` | Tài liệu báo cáo tại môi trường làm việc |

Các thư mục dữ liệu, tệp thực thi, kết quả, biểu đồ và `docs/` đang được bỏ qua trong Git; bản clone có thể không chứa chúng.

## Chuẩn bị môi trường

- GCC có hỗ trợ OpenMP và GNU Make.
- Python 3 cùng NumPy, pandas và Matplotlib.
- Bash; trên Windows có thể dùng MSYS2 hoặc Git Bash, với GCC và Make có trong `PATH`.

```bash
git clone https://github.com/vinh73324-dev/K-MEANS-SONG-SONG.git
cd K-MEANS-SONG-SONG
python -m pip install numpy pandas matplotlib
```

## Quy trình thực nghiệm tự động

Script Bash điều phối việc biên dịch lại bốn chương trình, kiểm tra thư viện Python, gọi benchmark rồi tổng hợp bảng và biểu đồ:

```bash
bash scripts/run_experiments.sh
```

Cách gọi bằng `bash` không yêu cầu cấp quyền thực thi bằng `chmod`. Có thể chọn Python bằng biến môi trường `PYTHON`. Benchmark sinh dữ liệu khi tệp đầu vào thiếu hoặc rỗng, chạy một lượt khởi động và năm lượt ghi số liệu cho mỗi cấu hình. Các mức luồng là 1, 2, 4, 8, 12 và 16; nhóm khảo sát riêng số chiều và số cụm dùng bản song song 16 luồng.

Lệnh mặc định chạy lần lượt **khảo sát K-means và tích vô hướng → so sánh random/K-means++ qua seed 17–26 → tổng hợp bảng và biểu đồ**. Không cần chạy thêm lệnh so sánh khởi tạo để hoàn tất quy trình. Các kết quả cùng tên trong `results/` được cập nhật sau khi từng nhóm khảo sát chạy thành công; lưu riêng số liệu cũ nếu cần giữ lại.

Nếu chỉ muốn chạy lại nhóm khảo sát khởi tạo:

```bash
bash scripts/run_experiments.sh --compare-init
```

Để tổng hợp các CSV tương thích đã có:

```bash
python scripts/plot_results.py
```

Biểu đồ được xuất vào `plots/`, các bảng tổng hợp vào `results/`, bản tổng kết tại `results/tong_ket.md`. Script tự động dừng khi một bước báo lỗi.

## Biên dịch và chạy từng chương trình

Thực hiện từ thư mục gốc dự án trong Bash:

```bash
make all
mkdir -p results
python scripts/generate_data.py kmeans
python scripts/generate_data.py dot
```

Trên Windows với MSYS2 UCRT64, dùng `mingw32-make all`. Makefile tự chọn phần mở rộng `.exe` và lệnh tạo thư mục phù hợp với Windows. Cờ biên dịch mặc định là `-O3 -Wall -Wextra -fopenmp`.

Các ví dụ sau dùng tên tệp thực thi trên Linux. Trên Windows, thêm `.exe` nếu GCC tạo phần mở rộng này.

```bash
./bin/kmeans_seq data/kmeans/sweep/base.csv blobs base 1 results/check_kmeans.csv none
./bin/kmeans_par data/kmeans/sweep/base.csv blobs base 1 results/check_kmeans.csv none 16
./bin/dot_seq data/dot_product/small.csv small 1 results/check_dot.csv
./bin/dot_par data/dot_product/small.csv small 1 results/check_dot.csv 16
```

Tham số K-means lần lượt là tệp đầu vào, nhãn loại dữ liệu, nhãn kích thước, mã lượt chạy, tệp CSV kết quả, tệp tâm/nhãn và số luồng (chỉ bản song song). `none` ở vị trí tệp tâm/nhãn tắt xuất phân cụm. Số cụm được đọc từ dòng đầu tệp dữ liệu. Mặc định dùng khởi tạo `random`, seed 17, tối đa 100 vòng và ngưỡng dịch chuyển tâm `1e-6`. Có thể thêm `--init kmeans++ --seed 26` để thay phương pháp và seed; hai phiên bản dùng chung mô-đun khởi tạo. CSV lưu cả `init_method` và `seed`. Tệp CSV cũ khác định dạng được từ chối ghi nối tiếp; hãy chọn tệp đầu ra mới.

Tham số tích vô hướng lần lượt là tệp đầu vào, nhãn kích thước, mã lượt chạy, tệp kết quả và số luồng (chỉ bản song song). Khi ghi nhiều lượt vào cùng CSV, dùng mã lượt khác nhau.

## Dữ liệu và đánh giá

K-means dùng bộ mốc `N=100000`, `D=5`, `K=5`. Các khảo sát thay đổi số điểm (10000, 100000, 1000000), số chiều (2, 5, 10) hoặc số cụm yêu cầu (3, 5, 10). Tệp có dòng đầu `N,D,K`, tiếp theo là các tọa độ. Nhóm thay đổi K dùng cùng tọa độ của bộ mốc.

Tích vô hướng có ba độ dài vector: 100000, 5000000 và 20000000. Dòng đầu tệp là độ dài; hai dòng tiếp theo chứa các phần tử của hai vector, phân tách bằng dấu phẩy.

Kết quả K-means gồm SSE, số vòng lặp và thời gian; tích vô hướng ghi giá trị tích và thời gian. Khi kiểm chứng, đối chiếu hai phiên bản trên cùng dữ liệu và cấu hình. Thời gian tổng bằng thời gian đọc dữ liệu, khởi tạo và tính toán cộng lại. Công cụ tổng hợp sử dụng trung vị; speedup bằng thời gian tuần tự chia thời gian song song, efficiency bằng speedup chia số luồng. Cần phân biệt tăng tốc phần tính toán với tăng tốc tổng thời gian.

## Kiểm tra chương trình

Sau khi biên dịch, chạy các kiểm tra giao diện dòng lệnh, kết quả tuần tự–song song, seed, cụm trùng tọa độ và bảo vệ CSV cũ:

```bash
python -m unittest discover -s tests -v
gcc -Wall -Wextra -Isrc/common tests/test_kmeans_init.c src/common/kmeans_init.c -o bin/test_kmeans_init -lm
./bin/test_kmeans_init
```

Trên Windows có thể dùng tên `bin/test_kmeans_init.exe` cho tệp kiểm tra.

Sau một lượt chạy đầy đủ, kiểm tra số cấu hình, số lượt, kết quả đối chiếu và các tệp đầu ra bằng `python tests/validate_pipeline_results.py`.

## Quy ước làm việc

Tạo nhánh riêng cho từng phần việc, không push trực tiếp lên `main`. Trước khi đề nghị hợp nhất, kiểm tra phần mã đã sửa, khả năng biên dịch và kết quả đối chiếu tuần tự–song song liên quan. Ghi nhận hỗ trợ AI theo từng prompt trong `AI_USAGE.md`.

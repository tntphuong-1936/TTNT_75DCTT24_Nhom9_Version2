# THE STUDENT PLAN

Ứng dụng Streamlit quản lý thời gian biểu cá nhân và so sánh hai thuật toán tối ưu hóa KHA/SMA.

## 1. Cài đặt

```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
```

Cài Microsoft ODBC Driver 17 for SQL Server và cấu hình SQL Server trong `database/connection.py`.

## 2. Cấu hình kết nối

Mở `database/connection.py`, sửa `SERVER` đúng tên SQL Server trên máy của bạn. Database mặc định là `PastelPlanDB`.

## 3. Cập nhật SQL hỗ trợ lịch sử

Mở SSMS, chọn database `PastelPlanDB`, chạy file `sql_optimizer_support.sql`.
Script chỉ tạo `LICH_SU_TOI_UU` và `KET_QUA_HOI_TU` nếu chưa tồn tại; không xóa dữ liệu.

Các bảng nghiệp vụ hiện có mà ứng dụng sử dụng:
- MON_HOC
- NHIEM_VU
- LICH_CO_DINH
- THOI_GIAN_RANH
- THOI_GIAN_BIEU

## 4. Chạy ứng dụng

```bash
streamlit run app.py --server.port 8502
```

Mở http://localhost:8502

## 5. Quy trình dùng chức năng tối ưu

1. Khai báo môn học và số giờ tự học mỗi tuần.
2. Khai báo nhiệm vụ; thời lượng cần là bội số của 30 phút.
3. Khai báo lịch cố định.
4. Khai báo thời gian rảnh.
5. Chọn trang “Tối ưu lịch KHA - SMA”, chọn tuần và chạy.
6. Xem Fitness, thời gian chạy, số đơn vị chưa xếp và biểu đồ hội tụ.
7. Chỉ chọn lưu nếu thuật toán tạo được lịch hợp lệ và không còn đơn vị chưa xếp.

## 6. Quy ước

- Tuần từ thứ Hai đến Chủ Nhật.
- Mỗi đơn vị học là 30 phút.
- Mỗi ngày tối đa 8 giờ học; thời lượng lớp học cố định được tính nếu LoaiHoatDong có HOC, STUDY, ON_TAP hoặc TU_HOC.
- Lịch thủ công trong THOI_GIAN_BIEU được xem là thời gian đã chiếm.
- Các lịch do KHA/SMA tạo ở lần tối ưu trước được thay thế khi người dùng lưu lịch mới.
- KHA và SMA dùng chung dữ liệu, bộ giải mã, ràng buộc và hàm Fitness.

## 7. Lưu ý về thực nghiệm

KHA/SMA trong project là các phiên bản tối ưu hóa liên tục trên random-key, được điều chỉnh để giải bài toán lập lịch rời rạc qua bộ giải mã và cơ chế sửa lời giải. Khi viết báo cáo, cần mô tả đúng cách mã hóa/giải mã và thông số thực nghiệm của phiên bản này; không ghi các kết quả minh họa thành kết quả thực nghiệm.


## 8. Mô hình thuật toán

KHA và SMA được triển khai trên không gian liên tục random-key. Mỗi gene điều khiển vị trí ưu tiên tìm kiếm của một đơn vị học 30 phút; `encoding.py` giải mã các gene thành lịch rời rạc bằng cách tìm slot hợp lệ. `repair.py` kiểm tra các ràng buộc cứng. Đây là cách thích nghi thuật toán liên tục cho bài toán lập lịch rời rạc, cần được mô tả rõ trong báo cáo.

## 9. Giả định dữ liệu cần kiểm tra trên SQL Server

- `LICH_CO_DINH` có các cột: `MaLichCoDinh, TenHoatDong, Thu, GioBatDau, GioKetThuc, LoaiHoatDong, DiaDiem, TrangThai`.
- `THOI_GIAN_RANH` có các cột: `Thu, GioBatDau, GioKetThuc, TrangThai`.
- `THOI_GIAN_BIEU` có các cột: `MaNhiemVu, MaMon, NgayHoc, GioBatDau, GioKetThuc, LoaiHoatDong, NguonTao, TrangThai, GhiChu`.
- Mã thứ trong SQL Server: 2=Thứ Hai đến 8=Chủ Nhật.
- Các giá trị `TrangThai` hoàn thành được loại khỏi tối ưu là `HOAN_THANH` hoặc `DA_HOAN_THANH`; `DA_HUY` cũng bị loại.

Nếu schema thực tế khác các giả định trên, cần điều chỉnh các truy vấn tương ứng trước khi chạy chức năng đó.


## 10. Giao diện tối ưu KHA – SMA

Trang **Tối ưu lịch KHA - SMA** được bố trí lại theo quy trình sử dụng thực tế:
- Cột thiết lập tuần và tham số quần thể/số vòng lặp.
- Hiển thị kết quả thực tế của KHA và SMA sau khi chạy, không dùng số liệu mẫu.
- Các tab xem thời gian biểu, đường cong hội tụ, bảng so sánh và thực nghiệm 30 lần.
- Chỉ cho phép lưu lịch khi kết quả hợp lệ và không còn đơn vị học chưa xếp.
- Lịch được lưu vào thời gian biểu chính; lịch thủ công không bị ghi đè.

Giao diện sử dụng dữ liệu lấy từ SQL Server và kết quả do các module `algorithms/`, `optimizer/` tạo ra.


## 11. Sửa lỗi lưu lịch sử tối ưu

- `optimizer/persistence.py` tự kiểm tra và bổ sung các cột còn thiếu của
  `LICH_SU_TOI_UU` và `KET_QUA_HOI_TU` trước khi ghi lịch sử.
- Cơ chế migration không xóa bảng hoặc dữ liệu cũ; khóa mới được cấp bằng
  IDENTITY (bảng mới) hoặc SEQUENCE (bảng cũ thiếu cột khóa).
- `optimizer/data_loader.py` loại bỏ cảnh báo trùng lặp trong cùng một lần tải dữ liệu.
- Nhiệm vụ có Deadline trước ngày đầu tuần được chọn vẫn được loại khỏi tuần đó;
  hệ thống hiển thị cảnh báo một lần để người dùng kiểm tra Deadline hoặc chọn tuần phù hợp.

Lưu ý: migration SQL được thực thi tự động khi ứng dụng gọi `save_run_history`.
Hãy sao lưu database trước khi chạy phiên bản mới trên dữ liệu quan trọng.


### Bản vá lỗi `Invalid column name 'MaLichSu'`

Phần migration lịch sử được tách thành nhiều lệnh SQL riêng biệt. Mỗi `ALTER TABLE`
được thực thi xong trước khi truy vấn/ghi dữ liệu tham chiếu cột mới. Cách này tránh
lỗi SQL Server biên dịch cả batch trước khi cột được bổ sung. Tương tự áp dụng cho
`KET_QUA_HOI_TU.MaLichSu` và khóa `MaKetQua`.


## 12. Chạy riêng KHA, riêng SMA và chạy đồng thời

Tại trang **Tối ưu lịch học tự động**, có ba nút:
- **Chạy KHA**: chỉ chạy thuật toán KHA lập lịch.
- **Chạy SMA**: chỉ chạy thuật toán SMA lập lịch.
- **Chạy cả hai**: chạy KHA và SMA đồng thời bằng hai worker độc lập trên cùng dữ liệu tuần.

Kết quả riêng được giữ lại trong phiên làm việc để người dùng xem và lưu lịch hợp lệ.

## 13. Thực nghiệm KHA trên bốn hàm Benchmark

Đây là module nghiên cứu độc lập, không dùng Fitness của bài toán thời khóa biểu:
- `benchmarks/functions.py`: Sphere, Rosenbrock, Rastrigin, Ackley.
- `benchmarks/original_kha.py`: KHA liên tục theo ba cơ chế chuyển động và các toán tử di truyền thích nghi.
- `benchmarks/experiment.py`: chạy nhiều lần độc lập và tính Best, Mean, Std, thời gian trung bình.
- `run_benchmark.py`: chạy thực nghiệm từ Terminal.

Cấu hình mặc định trên giao diện: D=30, N=30, 500 vòng lặp, 30 lần chạy/hàm.
Kết quả được tính từ lần chạy thực tế và có thể tải về CSV. Không sử dụng số liệu minh họa trong hình làm kết quả nghiên cứu.

Tham khảo thuật toán:
Gandomi, A. H., & Alavi, A. H. (2012). *Krill herd: A new bio-inspired optimization algorithm*.
Communications in Nonlinear Science and Numerical Simulation, 17(12), 4831–4845.
https://doi.org/10.1016/j.cnsns.2012.05.010


## Chạy thực nghiệm SMA trên các hàm Benchmark

Project có hai phần SMA tách biệt:

- `algorithms/sma.py`: SMA mã hóa random-key dùng để tối ưu lịch học THE STUDENT PLAN.
- `benchmarks/original_sma.py`: SMA liên tục dùng để đánh giá trên Sphere, Rosenbrock, Rastrigin và Ackley.

Để tạo dữ liệu cho Bảng 3.5 trong báo cáo, mở Terminal tại thư mục chứa `app.py` và chạy:

```bash
pip install -r requirements.txt
python run_sma_benchmark.py --dimension 30 --population 30 --iterations 500 --runs 30 --seed 2026
```

Kết quả được lưu tại:

- `benchmarks/results/sma_benchmark_results.csv`: bảng tổng hợp Best, Mean, Std và thời gian trung bình.
- `benchmarks/results/sma_benchmark_raw_runs.json`: kết quả chi tiết từng lần chạy, gồm seed, fitness, thời gian, lịch sử hội tụ và nghiệm tốt nhất.

Để so sánh công bằng với KHA, sử dụng cùng cấu hình và seed ở lệnh chạy KHA:

```bash
python run_benchmark.py --dimension 30 --population 30 --iterations 500 --runs 30 --seed 2026
```

Lưu ý: kết quả Benchmark không phải kết quả lập lịch của THE STUDENT PLAN. Không dùng CSV Benchmark để điền các bảng 4.7–4.10.

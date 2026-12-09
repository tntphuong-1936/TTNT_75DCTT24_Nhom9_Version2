# THE STUDENT PLAN – Tối ưu hóa lịch học bằng KHA và SMA

**Đề tài:** Nghiên cứu, so sánh thuật toán Krill Herd Algorithm (KHA) và Slime Mould Algorithm (SMA), ứng dụng trong tối ưu hóa lịch học.

**Môn học:** Trí tuệ nhân tạo (TTNT)  
**Lớp:** 75DCTT24  
**Nhóm:** 9

---

## 1. Giới thiệu đề tài

THE STUDENT PLAN là ứng dụng hỗ trợ xây dựng và tối ưu hóa thời khóa biểu tự học cho sinh viên.

Dự án nghiên cứu và ứng dụng hai thuật toán tối ưu hóa lấy cảm hứng từ tự nhiên:

- **Krill Herd Algorithm (KHA):** Thuật toán tối ưu hóa dựa trên hành vi di chuyển và tìm kiếm thức ăn của đàn nhuyễn thể.
- **Slime Mould Algorithm (SMA):** Thuật toán tối ưu hóa mô phỏng hành vi tìm kiếm thức ăn và thích nghi của nấm nhầy.

Hai thuật toán được tích hợp vào hệ thống nhằm tìm kiếm lịch học phù hợp với các mục tiêu và ràng buộc đã thiết lập.

## 2. Mục tiêu dự án

- Tìm hiểu cơ sở lý thuyết và nguyên lý hoạt động của KHA và SMA.
- Xây dựng và triển khai hai thuật toán bằng Python.
- Thiết kế mô hình tối ưu hóa lịch học cho sinh viên.
- Tích hợp KHA và SMA vào ứng dụng THE STUDENT PLAN.
- Thực nghiệm, đánh giá và so sánh hiệu quả của hai thuật toán.

## 3. Chức năng chính

- Quản lý thông tin phục vụ lập lịch học.
- Xây dựng lịch học tự động bằng thuật toán KHA.
- Xây dựng lịch học tự động bằng thuật toán SMA.
- So sánh kết quả tối ưu giữa hai thuật toán.
- Đánh giá chất lượng lịch học thông qua hàm Fitness.
- Hiển thị và trực quan hóa kết quả tối ưu hóa.

## 4. Công nghệ sử dụng

| Công nghệ | Vai trò |
|---|---|
| Python | Ngôn ngữ lập trình chính |
| Streamlit | Xây dựng giao diện ứng dụng |
| SQL Server | Quản lý dữ liệu |
| KHA | Thuật toán tối ưu hóa thứ nhất |
| SMA | Thuật toán tối ưu hóa thứ hai |
| Matplotlib | Trực quan hóa kết quả |

## 5. Cấu trúc dự án

```text
TheStudentPlan/
│
├── algorithms/
│   ├── kha.py
│   ├── sma.py
│   ├── encoding.py
│   ├── fitness.py
│   └── repair.py
│
├── benchmarks/
│   ├── functions.py
│   ├── experiment.py
│   ├── original_kha.py
│   ├── original_sma.py
│   └── results/
│
├── database/
│   └── connection.py
│
├── optimizer/
│   ├── data_loader.py
│   ├── schedule_optimizer.py
│   ├── comparison.py
│   └── persistence.py
│
├── tests/
├── visualization/
├── app.py
├── requirements.txt
└── README.md
```

## 6. Cài đặt và chạy chương trình

### Bước 1. Cài đặt Python

Cài đặt Python và kiểm tra phiên bản:

```bash
python --version
```

### Bước 2. Tạo môi trường ảo (khuyến nghị)

```bash
python -m venv .venv
```

Kích hoạt trên Windows:

```bash
.venv\Scripts\activate
```

### Bước 3. Cài đặt thư viện

```bash
pip install -r requirements.txt
```

### Bước 4. Cấu hình cơ sở dữ liệu

- Cài đặt và khởi động SQL Server.
- Chuẩn bị cơ sở dữ liệu theo cấu trúc của dự án.
- Kiểm tra và điều chỉnh thông tin kết nối trong `database/connection.py` phù hợp với máy tính đang sử dụng.
- Cài đặt Microsoft ODBC Driver tương thích nếu cần.

### Bước 5. Khởi chạy ứng dụng

```bash
streamlit run app.py
```

Sau khi chạy, Streamlit sẽ cung cấp địa chỉ truy cập ứng dụng trên trình duyệt.

## 7. Thực nghiệm và đánh giá thuật toán

Dự án thực hiện thực nghiệm so sánh KHA và SMA trên các hàm benchmark phổ biến:

- Sphere
- Rosenbrock
- Rastrigin
- Ackley

Các tiêu chí đánh giá gồm:

- Giá trị Fitness tốt nhất (Best).
- Giá trị Fitness trung bình (Mean).
- Độ lệch chuẩn (Std).
- Thời gian thực thi trung bình (Average Time).

Kết quả thực nghiệm được lưu trong thư mục:

```text
benchmarks/results/
```

## 8. Tài liệu tham khảo

**Krill Herd Algorithm (KHA)**

Gandomi, A. H., & Alavi, A. H. (2012). Krill herd: A new bio-inspired optimization algorithm. *Communications in Nonlinear Science and Numerical Simulation.*

https://doi.org/10.1016/j.cnsns.2012.05.010

**Slime Mould Algorithm (SMA)**

Li, S., Chen, H., Wang, M., Heidari, A. A., & Mirjalili, S. (2020). Slime mould algorithm: A new method for stochastic optimization. *Future Generation Computer Systems.*

https://doi.org/10.1016/j.future.2020.03.055

## 9. Thông tin nhóm thực hiện

- **Nhóm:** 9
- **Lớp:** 75DCTT24
- **Trường:** Trường Đại học Công nghệ Giao thông vận tải
- **Đề tài:** Tối ưu hóa lịch học bằng hai thuật toán KHA và SMA – THE STUDENT PLAN

---

*Dự án được thực hiện phục vụ học tập và nghiên cứu trong khuôn khổ môn học Trí tuệ nhân tạo.*

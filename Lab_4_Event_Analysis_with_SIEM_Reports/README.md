# Lab 4 – Phân tích sự kiện qua báo cáo trong SIEM

**Mục tiêu:** hình thành kỹ năng thực hành làm việc với báo cáo trong SIEM.

**Nhiệm vụ:**

1. Tạo báo cáo `.csv` trong Wazuh từ sự kiện của các agent ở Lab 2 và Lab 3.
2. Tải tệp `report.csv` được cung cấp.
3. Dựng biểu đồ EPS (Events Per Second) của agent `windows10victim` trong khoảng Dec 13 2025 @ 06:46:45.000 – 08:15:19.000 và tính EPS (2 chữ số thập phân).

## Báo cáo

- [Lab_4_Report.md](Lab_4_Report.md) – đọc trực tiếp trên GitHub
- [Lab_4_Report.docx](Lab_4_Report.docx) – bản Word

## Kết quả

**EPS = 5 373 sự kiện / 5 314 giây ≈ 1.01**; EPS cực đại 52 sự kiện/giây.

## Tệp trong thư mục

| Đường dẫn | Nội dung |
|---|---|
| [data/report.csv](data/report.csv) | Dữ liệu của bài: 5 373 sự kiện (`timestamp`, `agent\.name`) |
| [data/report.xlsx](data/report.xlsx) | Bảng tính với các cột `time_no_ms`, `time_seconds`, `unique_seconds`, `events_count`, biểu đồ và ô `avg_eps` |
| [scripts/eps.py](scripts/eps.py) | Tính EPS từ CSV để kiểm tra chéo (Python 3, thư viện chuẩn; `--plot` cần matplotlib) |
| [docs/Lab_4_Report_RU.pdf](docs/Lab_4_Report_RU.pdf) | Báo cáo gốc tiếng Nga (đã bỏ trang bìa) |

Chạy script:

```bash
python3 scripts/eps.py data/report.csv
python3 scripts/eps.py data/report.csv --plot eps.png   # lưu biểu đồ
```

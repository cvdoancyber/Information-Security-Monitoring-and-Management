# Lab 4 – Phân tích sự kiện qua báo cáo trong SIEM

## Mục tiêu và nhiệm vụ

**Mục tiêu:** hình thành kỹ năng thực hành làm việc với báo cáo (report) trong SIEM.

**Mô tả:** tạo báo cáo trong SIEM Wazuh và phân tích tệp được cung cấp kèm bài tập.

Nhiệm vụ theo đề bài:

1. Tạo báo cáo trong SIEM Wazuh ở định dạng `.csv` dựa trên các sự kiện từ những agent đã kết nối ở Lab 2 và Lab 3.
2. Tải tệp báo cáo được cung cấp `report.csv`.
3. Với tệp ở mục 2, dựng biểu đồ trong khoảng thời gian **Dec 13 2025 @ 06:46:45.000 – Dec 13 2025 @ 08:15:19.000** thể hiện số sự kiện nhận được mỗi giây (EPS – Events Per Second) từ agent `windows10victim`, và tính giá trị EPS (làm tròn đến hai chữ số thập phân) trong khoảng thời gian đó.

## Môi trường thực hiện

| Thành phần | Giá trị |
|---|---|
| SIEM | Wazuh dashboard: Discover, Reporting |
| Agent | `001` – `WIN` (Windows Server 2022, Lab 2), `002` – `UBU-AGNT` (Ubuntu 22.04, Lab 3) |
| Dữ liệu phân tích | `report.csv` – 5 373 sự kiện của agent `windows10victim` |
| Công cụ | bảng tính LibreOffice Calc / Google Sheets ([`data/report.xlsx`](data/report.xlsx)); script Python [`scripts/eps.py`](scripts/eps.py) để kiểm tra chéo |

## 1. Tạo báo cáo CSV trong Wazuh

Mở **Explore → Discover** và chọn index pattern **`wazuh-alerts-*`** (hình 1). Đây là index chứa các alert do Wazuh server sinh ra – những sự kiện khớp rule có level từ 3 trở lên. Danh sách index pattern trong hình 1 không có `wazuh-archives-*` (index chứa toàn bộ sự kiện, chỉ có khi bật archives), nên báo cáo được tạo từ alert.

![Hình 1 – Chọn index pattern wazuh-alerts-\* trong Discover](images/fig01_discover_index_pattern.png)

*Hình 1 – Chọn index pattern wazuh-alerts-\* trong Discover*

> **Sửa so với báo cáo gốc:** báo cáo gốc viết là chọn index sự kiện «theo archive» (*индексацию событий по архиву*), nhưng hình 1 cho thấy index pattern được chọn là `wazuh-alerts-*`.

Thêm filter trường `agent.id`, toán tử **is one of**, giá trị `001` và `002` để chỉ giữ sự kiện của hai agent từ Lab 2 (`WIN`) và Lab 3 (`UBU-AGNT`) (hình 2). Truy vấn DQL tương đương: `agent.id: ("001" or "002")`.

![Hình 2 – Filter agent.id is one of 001, 002](images/fig02_filter_agent_id.png)

*Hình 2 – Filter agent.id is one of 001, 002*

Chức năng Reporting của Discover tạo CSV từ một saved search, vì vậy cần lưu truy vấn: nhấn **Save** (hình 3), đặt tên `Agent 001 and 002` (hình 4); về sau có thể mở lại bằng **Open** (hình 5).

![Hình 3 – Nút Save trên thanh công cụ của Discover](images/fig03_toolbar_save.png)

*Hình 3 – Nút Save trên thanh công cụ của Discover*

![Hình 4 – Lưu truy vấn với tên Agent 001 and 002](images/fig04_save_search_dialog.png)

*Hình 4 – Lưu truy vấn với tên Agent 001 and 002*

![Hình 5 – Saved search Agent 001 and 002 được mở trong Discover](images/fig05_saved_search_opened.png)

*Hình 5 – Saved search Agent 001 and 002 được mở trong Discover*

Chọn khoảng thời gian **Relative: 3 months ago → now** để bao quát toàn bộ thời gian thực hiện Lab 2 và Lab 3 (hình 6). Sau đó chọn **Reporting → Generate and download → Generate CSV** (hình 7); dashboard hiển thị thông báo *Generating report* trong lúc chuẩn bị tệp (hình 8).

![Hình 6 – Khoảng thời gian Relative: 3 months ago → now](images/fig06_relative_time_range.png)

*Hình 6 – Khoảng thời gian Relative: 3 months ago → now*

![Hình 7 – Menu Reporting: Generate CSV](images/fig07_reporting_generate_csv.png)

*Hình 7 – Menu Reporting: Generate CSV*

![Hình 8 – Thông báo Generating report](images/fig08_generating_report.png)

*Hình 8 – Thông báo Generating report*

Tệp `On_demand_report_….csv` được tải về; mở trong LibreOffice Calc thấy các cột `_index`, `_id`, `_version`, `_score`, `_source.agent.name`, `_source.agent.id`, `_source.manager.name`, `_source.rule.*`… với các alert của agent `WIN` từ index `wazuh-alerts-4.x-2025.11.19` (hình 9).

![Hình 9 – Báo cáo CSV đã tạo, mở trong LibreOffice Calc](images/fig09_generated_csv.png)

*Hình 9 – Báo cáo CSV đã tạo, mở trong LibreOffice Calc*

> **Sửa so với báo cáo gốc:** chú thích hình 9 của bản gốc («окно выполнения генерации отчёта» – cửa sổ tạo báo cáo) không đúng nội dung hình; hình là tệp CSV đã tạo.

## 2. Tải tệp report.csv

Tải tệp `report.csv` từ trang bài tập trên hệ thống học tập (hình 10). Tệp có 5 373 dòng dữ liệu với hai cột: `timestamp` – thời điểm sự kiện, độ chính xác mili giây, dạng `Dec 13 2025 @ 06:46:45.792`, và `agent\.name` – toàn bộ là `windows10victim` (hình 11). Dữ liệu được lưu trong repo: [`data/report.csv`](data/report.csv) (hai cột dữ liệu trích từ workbook [`data/report.xlsx`](data/report.xlsx)).

![Hình 10 – Trang bài tập với tệp report.csv](images/fig10_task_page_report_csv.png)

*Hình 10 – Trang bài tập với tệp report.csv*

![Hình 11 – Nội dung report.csv: cột timestamp và agent.name](images/fig11_report_csv_content.png)

*Hình 11 – Nội dung report.csv: cột timestamp và agent.name*

## 3. Dựng biểu đồ EPS và tính EPS

### 3.1. Chuẩn bị dữ liệu theo từng giây

Thêm các cột tính toán vào bảng tính:

| Cột | Tiêu đề | Công thức (ô đầu tiên) | Ý nghĩa |
|---|---|---|---|
| C | `time_no_ms` | `=MID(A2, FIND("@", A2) + 2, 8)` | cắt chuỗi `hh:mm:ss` sau ký tự `@`, bỏ phần mili giây |
| D | `time_seconds` | `=HOUR(C2)*3600 + MINUTE(C2)*60 + SECOND(C2)` | đổi thời điểm sang số giây kể từ 00:00:00 |
| E | `unique_seconds` | E2: `=MIN(D:D)`; E3: `=IF(AND(E2+1<=MAX(D:D), E2+1>=MIN(D:D)), E2+1, 0)` | dãy liên tục mọi giây từ giây đầu đến giây cuối, kể cả giây không có sự kiện; vượt quá giây cuối thì trả 0 |
| F | `events_count` | `=COUNTIF($D:$D, E2)` | số sự kiện trong mỗi giây – EPS tức thời |

Công thức được viết với dấu phân cách `,`; LibreOffice Calc với locale tiếng Nga dùng `;` (ví dụ `=COUNTIF($D:$D; E2)`). Cột E chạy từ 24 405 (06:46:45) đến 29 718 (08:15:18) – tổng cộng 5 314 giây (ô E2:E5315), các dòng sau đó bằng 0.

![Hình 12 – Cột time_no_ms: tách thời gian bằng MID/FIND](images/fig12_time_no_ms.png)

*Hình 12 – Cột time_no_ms: tách thời gian bằng MID/FIND*

![Hình 13 – Cột time_seconds: đổi thời gian sang giây](images/fig13_time_seconds.png)

*Hình 13 – Cột time_seconds: đổi thời gian sang giây*

![Hình 14 – Cột unique_seconds: giá trị đầu =MIN(D:D)](images/fig14_unique_seconds_min.png)

*Hình 14 – Cột unique_seconds: giá trị đầu =MIN(D:D)*

![Hình 15 – Cột unique_seconds: sinh dãy giây liên tục](images/fig15_unique_seconds_sequence.png)

*Hình 15 – Cột unique_seconds: sinh dãy giây liên tục*

![Hình 16 – Cột events_count: số sự kiện trong mỗi giây (COUNTIF)](images/fig16_events_count.png)

*Hình 16 – Cột events_count: số sự kiện trong mỗi giây (COUNTIF)*

### 3.2. Biểu đồ EPS

Biểu đồ cột thể hiện `events_count` theo `unique_seconds` cho agent `windows10victim` (hình 17).

![Hình 17 – Biểu đồ EPS của agent windows10victim](images/fig17_eps_chart.png)

*Hình 17 – Biểu đồ EPS của agent windows10victim*

Nhận xét: luồng sự kiện có dạng đột biến (burst). Khoảng 76 % số sự kiện (4 077/5 373) đến trong khoảng 10 phút đầu (06:46:45–06:57:00), cực đại 52 sự kiện/giây (lúc 06:48:28, 06:48:34 và 06:57:12); thời gian còn lại phần lớn là 0–2 sự kiện/giây và chỉ 590 trong 5 314 giây có sự kiện. Vì vậy khi định cỡ (sizing) SIEM cần tính cả EPS cực đại chứ không chỉ EPS trung bình.

> **Lưu ý về vùng dữ liệu:** biểu đồ trong workbook lấy cả các dòng có `unique_seconds = 0` ở cuối bảng (nhãn «0» ở cuối trục X). Nên giới hạn vùng dữ liệu của biểu đồ là `E2:F5315`.

### 3.3. Tính EPS

EPS trung bình được tính bằng hàm `AVERAGEIF` (hình 18):

```text
=AVERAGEIF(E2:E5374, ">0", F2:F5374)   →   1.011102747
```

Hàm lấy trung bình `events_count` trên các dòng có `unique_seconds > 0`, tức trên toàn bộ 5 314 giây của khoảng thời gian, kể cả các giây không có sự kiện. Điều này tương đương với công thức:

EPS = N / T = 5 373 / 5 314 ≈ 1.0111 ≈ **1.01** sự kiện/giây,

trong đó N là số sự kiện, T là độ dài khoảng đề bài: 06:46:45.000 – 08:15:19.000 = 1 giờ 28 phút 34 giây = 5 314 giây, khớp với số giây của cột E. Nếu chỉ lấy trung bình trên 590 giây có sự kiện thì được 9.11 – đó là cường độ trung bình của các đợt burst, không phải EPS của khoảng thời gian.

![Hình 18 – Tính EPS trung bình bằng AVERAGEIF](images/fig18_avg_eps.png)

*Hình 18 – Tính EPS trung bình bằng AVERAGEIF*

Kiểm tra chéo bằng script [`scripts/eps.py`](scripts/eps.py) (chỉ dùng thư viện chuẩn của Python) cho cùng kết quả:

```text
$ python3 scripts/eps.py data/report.csv
Agent                  : windows10victim
Khoảng thời gian       : 2025-12-13 06:46:45 -> 2025-12-13 08:15:19 (5314 s)
Số sự kiện             : 5373
EPS trung bình         : 1.0111 ~ 1.01
Số giây có sự kiện     : 590
EPS cực đại            : 52 (lúc 06:48:28)
TB trên giây có sự kiện: 9.11
```

**Trả lời: EPS = 1.01.**

> **Sửa so với báo cáo gốc:** bản gốc ghi tính bằng «hàm AVERAGE» nhưng công thức thực tế là `AVERAGEIF`; đề bài gốc tham chiếu «tệp ở mục 3» – đúng ra là tệp tải ở mục 2; các tiêu đề trống ở cuối bản gốc đã được bỏ.

## Kết luận

Trong bài lab đã:

- tạo báo cáo CSV trong Wazuh từ saved search `Agent 001 and 002` (index `wazuh-alerts-*`, filter `agent.id` là `001`, `002`, khoảng thời gian 3 tháng) bằng Reporting → Generate CSV;
- xử lý tệp `report.csv` trong bảng tính: tách thời gian, đổi sang giây, sinh dãy giây liên tục và đếm số sự kiện mỗi giây;
- dựng biểu đồ EPS của agent `windows10victim` trong khoảng 06:46:45–08:15:19 ngày 13/12/2025 và tính EPS trung bình **1.01** sự kiện/giây; kết quả được kiểm tra lại bằng script Python.

Luồng sự kiện có tính đột biến rõ rệt: EPS trung bình chỉ khoảng 1 nhưng cực đại đạt 52 sự kiện/giây.

## Tài liệu tham khảo

1. Wazuh documentation. Visualization and dashboard (NIST 800-53): tạo báo cáo CSV từ Discover. – <https://documentation.wazuh.com/4.13/compliance/nist/visualization-and-dashboard.html>
2. Báo cáo gốc tiếng Nga: [`docs/Lab_4_Report_RU.pdf`](docs/Lab_4_Report_RU.pdf).

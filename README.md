# Information Security Monitoring and Management (SIEM Wazuh)

Báo cáo thực hành môn **«Система мониторинга и управление информационной безопасностью»** – Hệ thống giám sát và quản lý an toàn thông tin (Information Security Monitoring and Management). Các bài lab xây dựng quanh SIEM **Wazuh**: triển khai Wazuh server, kết nối endpoint Windows và Linux làm nguồn sự kiện (event source), phân tích sự kiện qua báo cáo.

Mỗi bài lab gồm báo cáo dạng Markdown (đọc trực tiếp trên GitHub) và Word (`.docx`), ảnh chụp màn hình, cấu hình/script và báo cáo gốc tiếng Nga. Báo cáo viết bằng tiếng Việt; thuật ngữ chuyên ngành giữ nguyên tiếng Anh.

## Danh sách bài lab

| Lab | Chủ đề | Báo cáo |
|---|---|---|
| 1 | [Triển khai SIEM Wazuh](Lab_1_Deploying_SIEM_Wazuh/) – VM all-in-one, tệp mật khẩu mặc định, `wazuh-passwords-tool.sh`, các mục Status và Logs, nguồn log được thu thập | [md](Lab_1_Deploying_SIEM_Wazuh/Lab_1_Report.md) · [docx](Lab_1_Deploying_SIEM_Wazuh/Lab_1_Report.docx) |
| 2 | [Audit bảo mật trên Windows và kết nối với SIEM](Lab_2_Windows_Security_Audit_and_SIEM/) – Sysmon + cấu hình SwiftOnSecurity, audit Process Creation (4688 kèm command line), Wazuh agent, thu thập qua eventchannel | [md](Lab_2_Windows_Security_Audit_and_SIEM/Lab_2_Report.md) · [docx](Lab_2_Windows_Security_Audit_and_SIEM/Lab_2_Report.docx) |
| 3 | [Audit bảo mật trên Linux và kết nối với SIEM](Lab_3_Linux_Security_Audit_and_SIEM/) – AuditD + rule Neo23x0, Wazuh agent, thu thập `/var/log/audit/audit.log` | [md](Lab_3_Linux_Security_Audit_and_SIEM/Lab_3_Report.md) · [docx](Lab_3_Linux_Security_Audit_and_SIEM/Lab_3_Report.docx) |
| 4 | [Phân tích sự kiện qua báo cáo trong SIEM](Lab_4_Event_Analysis_with_SIEM_Reports/) – Discover, saved search, Generate CSV, biểu đồ và tính EPS | [md](Lab_4_Event_Analysis_with_SIEM_Reports/Lab_4_Report.md) · [docx](Lab_4_Event_Analysis_with_SIEM_Reports/Lab_4_Report.docx) |

## Mô hình triển khai

```text
Windows Server 2022 ── agent WIN (001) ──────┐   1514/TCP: sự kiện
  Sysmon, audit 4688                          │   1515/TCP: enrollment
                                              ├──► Wazuh server 192.168.31.106 ──► Wazuh indexer ──► Wazuh dashboard
Ubuntu 22.04 ── agent UBU-AGNT (002) ────────┘    (manager + Filebeat)            (alert, index)     (Discover, Reporting)
  AuditD + rule Neo23x0
```

## Cấu trúc repo

```text
.
├── Lab_1_Deploying_SIEM_Wazuh/
│   ├── Lab_1_Report.md / .docx        # báo cáo
│   ├── images/                        # ảnh chụp màn hình
│   ├── scripts/                       # liệt kê nguồn log được thu thập (a–z)
│   └── docs/                          # đề bài, báo cáo gốc tiếng Nga
├── Lab_2_Windows_Security_Audit_and_SIEM/
│   ├── Lab_2_Report.md / .docx
│   ├── images/
│   ├── config/                        # khối <localfile> cho agent Windows (4688, Sysmon 1 và 3)
│   └── docs/                          # báo cáo gốc tiếng Nga
├── Lab_3_Linux_Security_Audit_and_SIEM/
│   ├── Lab_3_Report.md / .docx
│   ├── images/
│   ├── config/                        # khối <localfile> đọc audit.log
│   └── docs/                          # báo cáo gốc tiếng Nga
└── Lab_4_Event_Analysis_with_SIEM_Reports/
    ├── Lab_4_Report.md / .docx
    ├── images/
    ├── data/                          # report.csv, report.xlsx (bảng tính EPS)
    ├── scripts/                       # eps.py – tính EPS từ CSV
    └── docs/                          # báo cáo gốc tiếng Nga
```

## Ghi chú

- Các tệp `docs/Lab_N_Report_RU.pdf` là báo cáo gốc bằng tiếng Nga (đã bỏ trang bìa). Các lỗi được sửa trong báo cáo tiếng Việt được ghi rõ ở các mục «Sửa so với báo cáo gốc».
- Mật khẩu của các tài khoản mặc định (trừ `admin` – đáp án của Lab 1) đã được che trong ảnh chụp màn hình.
- `report.csv` / `report.xlsx` của Lab 4 là dữ liệu đi kèm bài tập.

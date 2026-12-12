# Lab 3 – Cấu hình audit bảo mật trên Linux và kết nối với SIEM

**Mục tiêu:** hình thành kỹ năng thực hành làm việc với sự kiện bảo mật trong Linux.

**Nhiệm vụ:**

1. Cài đặt Ubuntu 22.04 Desktop.
2. Cài đặt AuditD.
3. Áp dụng rule AuditD từ GitHub (Neo23x0).
4. Kiểm tra sự kiện bằng `sudo tail /var/log/audit/audit.log`.
5. Cài Wazuh agent, kiểm tra agent xuất hiện trong SIEM.
6. Cấu hình agent gửi nhật ký AuditD tới SIEM.

## Báo cáo

- [Lab_3_Report.md](Lab_3_Report.md) – đọc trực tiếp trên GitHub
- [Lab_3_Report.docx](Lab_3_Report.docx) – bản Word

## Môi trường

- Endpoint: Ubuntu 22.04.4 LTS Desktop trên VMware Workstation (image của môn học – <https://disk.yandex.ru/d/pP23Q6wDZlFt8A>).
- AuditD 3.0.7 với bộ rule [Neo23x0/auditd](https://github.com/Neo23x0/auditd).
- Wazuh agent 4.14.0 (`UBU-AGNT`, ID `002`) kết nối tới Wazuh server `192.168.31.106`.

## Tệp trong thư mục

| Đường dẫn | Nội dung |
|---|---|
| [config/agent_localfile_auditd.xml](config/agent_localfile_auditd.xml) | Khối `<localfile>` đọc `/var/log/audit/audit.log` (`log_format` `audit`) |
| [docs/Lab_3_Report_RU.pdf](docs/Lab_3_Report_RU.pdf) | Báo cáo gốc tiếng Nga (đã bỏ trang bìa) |

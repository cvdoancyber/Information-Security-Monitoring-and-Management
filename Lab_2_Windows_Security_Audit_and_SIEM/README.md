# Lab 2 – Cấu hình audit bảo mật trên Windows và kết nối với SIEM

**Mục tiêu:** hình thành kỹ năng thực hành làm việc với sự kiện bảo mật trong Windows.

**Nhiệm vụ:**

1. Triển khai VM Windows 10 được cung cấp hoặc tự cài hệ điều hành.
2. Cài đặt Sysmon từ trang chính thức của Microsoft.
3. Áp dụng cấu hình Sysmon từ GitHub (SwiftOnSecurity).
4. Kiểm tra sự kiện Sysmon trong Event Viewer.
5. Bật Audit process tracking (Success, Failure) trong Local Security Policy.
6. Bật «Include command line in process creation events» trong Local Group Policy Editor.
7. Cài Wazuh agent, kiểm tra agent xuất hiện trong SIEM.
8. Gửi tới SIEM sự kiện Security 4688 và Sysmon Event ID 1, 3.

## Báo cáo

- [Lab_2_Report.md](Lab_2_Report.md) – đọc trực tiếp trên GitHub
- [Lab_2_Report.docx](Lab_2_Report.docx) – bản Word

## Môi trường

- Endpoint: Windows Server 2022 Datacenter Evaluation trên VMware Workstation (đề bài cho phép tự cài hệ điều hành thay cho VM Windows 10 của môn học – <https://disk.yandex.ru/d/eWdNR8MX-uoLRw>).
- Sysmon v15.15 với cấu hình [SwiftOnSecurity sysmon-config](https://github.com/SwiftOnSecurity/sysmon-config).
- Wazuh agent 4.14.0 (`WIN`, ID `001`) kết nối tới Wazuh server `192.168.31.106`.

## Tệp trong thư mục

| Đường dẫn | Nội dung |
|---|---|
| [config/agent_localfile_windows.xml](config/agent_localfile_windows.xml) | Các khối `<localfile>` thêm vào `ossec.conf` của agent: Security 4688, Sysmon 1 và 3 |
| [docs/Lab_2_Report_RU.pdf](docs/Lab_2_Report_RU.pdf) | Báo cáo gốc tiếng Nga (đã bỏ trang bìa) |

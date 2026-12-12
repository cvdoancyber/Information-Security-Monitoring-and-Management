# Lab 1 – Triển khai hệ thống SIEM Wazuh

**Mục tiêu:** hình thành kỹ năng thực hành với SIEM Wazuh: triển khai máy ảo có sẵn Wazuh và phân tích các thiết lập.

**Nhiệm vụ:**

1. Triển khai VM được cung cấp có cài sẵn Wazuh (tài khoản `ubuntu:ubuntu`).
2. Tìm tệp lưu mật khẩu của các tài khoản mặc định, chỉ ra mật khẩu của `admin`.
3. Đổi mật khẩu `admin` thành `itmoSmuib?123` bằng `wazuh-passwords-tool.sh`.
4. Mở Wazuh tại `http://127.0.0.1`, vào mục Status.
5. Vào mục Logs.
6. Liệt kê a–z các thư mục/tệp log được thu thập từ VM.

## Báo cáo

- [Lab_1_Report.md](Lab_1_Report.md) – đọc trực tiếp trên GitHub
- [Lab_1_Report.docx](Lab_1_Report.docx) – bản Word

## Kết quả chính

| Câu hỏi | Kết quả |
|---|---|
| Tệp chứa mật khẩu mặc định | `wazuh-install-files/wazuh-passwords.txt` trong archive `wazuh-install-files.tar` |
| Mật khẩu ban đầu của `admin` | `hL30C+vP1z.wX?zq51n3xg7wGUY8A.a1` |
| Lệnh đổi mật khẩu | `bash wazuh-passwords-tool.sh -u admin -p 'itmoSmuib?123'` |
| Nguồn log được thu thập (a–z) | `active-responses.log`, `dpkg.log`, `journald` |

## Môi trường

Máy ảo `WazuhServer.ova` do giảng viên cung cấp (Ubuntu, Wazuh all-in-one), chạy trên VMware Workstation 17 Pro: 4 GB RAM, 2 vCPU, ổ đĩa 50 GB, network adapter Bridged.

## Tệp trong thư mục

| Đường dẫn | Nội dung |
|---|---|
| [scripts/list_collected_logs.sh](scripts/list_collected_logs.sh) | Liệt kê các nguồn log (`<location>` trong `/var/ossec/etc/*.conf`) theo thứ tự a–z |
| [docs/Assignment_Lab_1_RU-VI.docx](docs/Assignment_Lab_1_RU-VI.docx) | Đề bài (tiếng Nga và tiếng Việt) |
| [docs/Lab_1_Report_RU.pdf](docs/Lab_1_Report_RU.pdf) | Báo cáo gốc tiếng Nga (đã bỏ trang bìa) |

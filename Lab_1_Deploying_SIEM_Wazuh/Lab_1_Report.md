# Lab 1 – Triển khai hệ thống SIEM Wazuh

## Mục tiêu và nhiệm vụ

**Mục tiêu:** hình thành kỹ năng thực hành với hệ thống SIEM (Security Information and Event Management) **Wazuh**: triển khai máy ảo có sẵn Wazuh và phân tích các thiết lập của nó.

Nhiệm vụ theo đề bài:

1. Triển khai máy ảo (VM) được cung cấp, có cài sẵn SIEM Wazuh (tài khoản `ubuntu:ubuntu`).
2. Theo tài liệu (documentation), tìm tệp lưu mật khẩu của các tài khoản mặc định của Wazuh và chỉ ra mật khẩu của tài khoản `admin`.
3. Dùng tiện ích `wazuh-passwords-tool.sh` đổi mật khẩu tài khoản `admin` thành `itmoSmuib?123`.
4. Mở Wazuh trong trình duyệt của VM tại `http://127.0.0.1`, chuyển đến mục **Status**.
5. Chuyển đến mục **Logs**.
6. Liệt kê theo thứ tự bảng chữ cái (a–z) các thư mục/tệp log mà Wazuh thu thập từ VM này.

## Môi trường thực hiện

| Thành phần | Giá trị |
|---|---|
| Hypervisor | VMware Workstation 17 Pro (host Linux) |
| Máy ảo | `WazuhServer`, nhập từ tệp `WazuhServer.ova` do giảng viên cung cấp |
| Tài nguyên VM | 4 GB RAM, 2 vCPU, ổ đĩa SATA 50 GB, network adapter chế độ Bridged |
| Hệ điều hành | Ubuntu, tài khoản `ubuntu` / `ubuntu` |
| Wazuh | triển khai all-in-one: Wazuh indexer, Wazuh server (manager và Filebeat), Wazuh dashboard |

## 1. Triển khai máy ảo WazuhServer

Trong VMware Workstation chọn **File → Open** (hình 1) và chỉ đến tệp `WazuhServer.ova` (hình 2).

![Hình 1 – VMware Workstation: menu File → Open](images/fig01_vmware_file_open.png)

*Hình 1 – VMware Workstation: menu File → Open*

![Hình 2 – Chọn tệp WazuhServer.ova](images/fig02_select_ova.png)

*Hình 2 – Chọn tệp WazuhServer.ova*

VMware chuyển đổi tệp OVA thành máy ảo VMware: đặt tên `WazuhServer`, chọn thư mục lưu và nhấn **Import** (hình 3). Sau khi nhập, kiểm tra cấu hình phần cứng: 4 GB RAM, 2 processor, ổ cứng 50 GB và network adapter ở chế độ **Bridged** (hình 4). Ở chế độ Bridged, VM nhận địa chỉ IP trong cùng mạng LAN với máy host, nhờ đó các agent ở Lab 2 và Lab 3 có thể kết nối tới Wazuh server.

![Hình 3 – Đặt tên, chọn thư mục lưu máy ảo và Import](images/fig03_import_vm.png)

*Hình 3 – Đặt tên, chọn thư mục lưu máy ảo và Import*

![Hình 4 – Cấu hình phần cứng của máy ảo WazuhServer](images/fig04_vm_settings.png)

*Hình 4 – Cấu hình phần cứng của máy ảo WazuhServer*

Khởi động VM và đăng nhập bằng tài khoản `ubuntu` / `ubuntu` (hình 5).

![Hình 5 – Đăng nhập Ubuntu bằng tài khoản ubuntu](images/fig05_ubuntu_login.png)

*Hình 5 – Đăng nhập Ubuntu bằng tài khoản ubuntu*

## 2. Tìm tệp chứa mật khẩu mặc định và mật khẩu của admin

Wazuh trên VM được cài bằng installation assistant `wazuh-install.sh`. Theo tài liệu Quickstart của Wazuh, mật khẩu của tất cả người dùng Wazuh indexer và Wazuh API nằm trong tệp `wazuh-passwords.txt` bên trong archive `wazuh-install-files.tar` do assistant tạo ra khi cài đặt (archive này còn chứa các chứng chỉ – certificates – của các thành phần). Cả hai tệp đều có sẵn trong thư mục home của `ubuntu` (hình 6).

![Hình 6 – Các tệp cài đặt có sẵn: wazuh-install-files.tar và wazuh-install.sh](images/fig06_install_files.png)

*Hình 6 – Các tệp cài đặt có sẵn: wazuh-install-files.tar và wazuh-install.sh*

Chuyển sang quyền root, ở lại thư mục chứa archive (hình 7) và in nội dung `wazuh-passwords.txt` ra màn hình (hình 8):

```bash
sudo su
cd /home/ubuntu
tar -O -xvf wazuh-install-files.tar wazuh-install-files/wazuh-passwords.txt
```

Ý nghĩa các tùy chọn: `-x` – trích xuất, `-v` – in tên tệp được xử lý, `-f` – chỉ định archive, `-O` (`--to-stdout`) – ghi nội dung ra stdout thay vì tạo tệp, nhờ đó mật khẩu không bị giải nén thành tệp trên đĩa.

![Hình 7 – Thư mục chứa wazuh-install-files.tar (quyền root)](images/fig07_root_install_dir.png)

*Hình 7 – Thư mục chứa wazuh-install-files.tar (quyền root)*

![Hình 8 – Nội dung wazuh-passwords.txt (mật khẩu các tài khoản khác đã được che)](images/fig08_wazuh_passwords_txt.png)

*Hình 8 – Nội dung wazuh-passwords.txt (mật khẩu các tài khoản khác đã được che)*

Tệp liệt kê 9 tài khoản:

| Tài khoản | Thành phần | Vai trò |
|---|---|---|
| `admin` | Wazuh indexer | quản trị web interface và Wazuh indexer, dùng để đăng nhập Wazuh dashboard |
| `anomalyadmin` | Wazuh indexer | anomaly detection trên web interface |
| `kibanaserver` | Wazuh indexer | Wazuh dashboard dùng để kết nối tới Wazuh indexer |
| `kibanaro` | Wazuh indexer | người dùng dashboard chỉ đọc mọi index, có toàn quyền trên index `.kibana` |
| `logstash` | Wazuh indexer | Filebeat dùng cho các thao tác CRUD trên index của Wazuh |
| `readall` | Wazuh indexer | quyền READ trên mọi index |
| `snapshotrestore` | Wazuh indexer | thực hiện snapshot và restore |
| `wazuh` | Wazuh API | người dùng của Wazuh API |
| `wazuh-wui` | Wazuh API | Wazuh dashboard dùng để gọi Wazuh API |

**Trả lời:** mật khẩu của các tài khoản mặc định được lưu trong tệp `wazuh-install-files/wazuh-passwords.txt` bên trong archive `wazuh-install-files.tar`; mật khẩu ban đầu của `admin` là `hL30C+vP1z.wX?zq51n3xg7wGUY8A.a1`.

> **Lưu ý bảo mật:** mật khẩu của các tài khoản khác trong hình 8 đã được che trước khi đưa lên repo. Ai đọc được `wazuh-install-files.tar` cũng có toàn bộ thông tin đăng nhập, vì vậy sau khi cài đặt cần đổi mật khẩu mặc định và cất archive ở nơi an toàn (hoặc xóa khỏi máy chủ nếu không cần thêm node).

## 3. Đổi mật khẩu tài khoản admin

Công cụ `wazuh-passwords-tool.sh` có sẵn trong Wazuh indexer tại `/usr/share/wazuh-indexer/plugins/opensearch-security/tools/wazuh-passwords-tool.sh`; cũng có thể tải bản từ kho gói của Wazuh (hình 9). Sau đó đổi mật khẩu `admin` (hình 10):

```bash
curl -so wazuh-passwords-tool.sh https://packages.wazuh.com/4.13/wazuh-passwords-tool.sh
bash wazuh-passwords-tool.sh -u admin -p 'itmoSmuib?123'
```

Mật khẩu được đặt trong dấu nháy đơn vì `?` là ký tự wildcard (glob) của shell.

![Hình 9 – Tải công cụ wazuh-passwords-tool.sh](images/fig09_download_passwords_tool.png)

*Hình 9 – Tải công cụ wazuh-passwords-tool.sh*

![Hình 10 – Đổi mật khẩu tài khoản admin bằng wazuh-passwords-tool.sh](images/fig10_change_admin_password.png)

*Hình 10 – Đổi mật khẩu tài khoản admin bằng wazuh-passwords-tool.sh*

Theo output ở hình 10, công cụ cập nhật internal users của Wazuh indexer (bản sao lưu cũ nằm trong `/etc/wazuh-indexer/internalusers-backup`), tạo password hash mới, chuyển `filebeat.yml` sang dùng username/password lưu trong Filebeat keystore, rồi kết thúc bằng cảnh báo `WARNING: Password changed. Remember to update the password in the Wazuh dashboard, Wazuh server, and Filebeat nodes if necessary, and restart the services.`

Tài khoản `admin` không chỉ dùng để đăng nhập dashboard mà còn được Filebeat dùng để gửi alert từ Wazuh server sang Wazuh indexer. Với triển khai all-in-one như VM này, công cụ tự cập nhật mật khẩu ở những chỗ cần thiết; chỉ cần khởi động lại dịch vụ và kiểm tra kết nối của Filebeat:

```bash
systemctl restart filebeat wazuh-dashboard
filebeat test output        # mong đợi: talk to server... OK
```

Trong triển khai phân tán (distributed), mật khẩu mới phải được cập nhật thủ công trên từng node Wazuh server:

```bash
echo '<ADMIN_PASSWORD>' | filebeat keystore add password --stdin --force
echo '<ADMIN_PASSWORD>' | /var/ossec/bin/wazuh-keystore -f indexer -k password
systemctl restart filebeat
```

## 4. Mở giao diện web của Wazuh và mục Status

Mở trình duyệt trong VM, truy cập `http://127.0.0.1` và đăng nhập bằng `admin` / `itmoSmuib?123` (hình 11) – đăng nhập thành công chứng tỏ mật khẩu mới đã có hiệu lực. Trang **Overview** báo chưa có agent nào được đăng ký và thống kê alert trong 24 giờ gần nhất: Critical 0, High 0, Medium 983, Low 20 (hình 12). Vì chưa có agent, các alert này do chính Wazuh server (agent `000`) sinh ra.

![Hình 11 – Đăng nhập Wazuh dashboard bằng tài khoản admin](images/fig11_dashboard_login.png)

*Hình 11 – Đăng nhập Wazuh dashboard bằng tài khoản admin*

![Hình 12 – Trang Overview sau khi đăng nhập](images/fig12_dashboard_overview.png)

*Hình 12 – Trang Overview sau khi đăng nhập*

Mục **Status** và **Logs** nằm trong nhóm **Server management** của menu chính (hình 13). Trang Status cho biết trạng thái các daemon của Wazuh manager (`wazuh-analysisd`, `wazuh-remoted`, `wazuh-logcollector`, `wazuh-modulesd`, …), thông tin phiên bản và thống kê agent.

![Hình 13 – Menu Server management với các mục Status và Logs](images/fig13_server_management_menu.png)

*Hình 13 – Menu Server management với các mục Status và Logs*

> **Lưu ý:** báo cáo gốc chỉ có ảnh menu (hình 13), không có ảnh chụp chính trang Status. Khi làm lại nên chụp thêm trang này để minh chứng các daemon đều ở trạng thái *running*.

## 5. Mục Logs

Trang **Logs** (Server management → Logs) hiển thị nhật ký hoạt động của chính Wazuh manager (`/var/ossec/logs/ossec.log`) và cho phép lọc theo daemon, theo mức log. Chọn **All daemons**, **All log levels** và tắt **Descending sort** để xem theo thứ tự thời gian tăng dần (hình 14): có thể thấy các daemon `wazuh-modulesd`, `wazuh-csyslogd`, `wazuh-dbd`, `wazuh-integratord`, `wazuh-agentlessd`, `wazuh-authd` (nhận kết nối enrollment ở cổng 1515), `wazuh-db` và Wazuh API (`:router`) khởi động lúc 15:47–15:48 ngày 04/10/2025.

![Hình 14 – Trang Logs: All daemons, tắt Descending sort](images/fig14_logs_page.png)

*Hình 14 – Trang Logs: All daemons, tắt Descending sort*

## 6. Danh sách log được thu thập (a–z)

Wazuh thu thập log của máy chủ theo các khối `<localfile>` trong `/var/ossec/etc/ossec.conf`; daemon `wazuh-logcollector` đọc các nguồn này (trên trang Logs có thể lọc daemon `wazuh-logcollector` để xem các tệp đang được phân tích). Để có danh sách đầy đủ, sắp xếp a–z, lấy giá trị `<location>` từ các tệp `*.conf` trong `/var/ossec/etc`, bỏ khoảng trắng, sắp xếp không phân biệt hoa thường theo tên tệp (phần sau dấu `/` cuối cùng) và đánh số (hình 15; script: [`scripts/list_collected_logs.sh`](scripts/list_collected_logs.sh)):

```bash
sudo find /var/ossec/etc -maxdepth 2 -type f -name '*.conf' \
    -exec sed -n 's/.*<location>\(.*\)<\/location>.*/\1/p' {} \; \
  | sed 's/^[[:space:]]\+//; s/[[:space:]]\+$//' \
  | awk '{k=$0; sub(".*/","",k); print tolower(k) "\t" $0}' \
  | sort -f | cut -f2 | nl -w1 -s'. '
```

![Hình 15 – Các nguồn log (localfile) sắp xếp a–z theo tên tệp](images/fig15_log_locations.png)

*Hình 15 – Các nguồn log (localfile) sắp xếp a–z theo tên tệp*

Kết quả gồm 3 nguồn log:

| # | Nguồn (`<location>`) | Nội dung |
|---|---|---|
| 1 | `/var/ossec/logs/active-responses.log` | nhật ký các lệnh active response của Wazuh |
| 2 | `/var/log/dpkg.log` | nhật ký cài đặt, nâng cấp, gỡ bỏ gói của Debian/Ubuntu |
| 3 | `journald` | systemd journal – nhật ký của hệ thống và các dịch vụ |

Theo cấu hình mặc định, `ossec.conf` còn có các khối `<localfile>` kiểu `command`/`full_command` (chạy định kỳ `df -P`, `netstat`, `last -n 20`); đó là kết quả của lệnh chứ không phải tệp log nên không có `<location>` và không nằm trong danh sách.

**Trả lời (a–z theo tên tệp):** `active-responses.log` (`/var/ossec/logs/`), `dpkg.log` (`/var/log/`), `journald`.

> **Sửa so với báo cáo gốc:** nguồn thứ ba là **`journald`** (systemd journal), không phải `journal`. Nếu sắp xếp theo đường dẫn đầy đủ thì thứ tự là `/var/log/dpkg.log` → `/var/ossec/logs/active-responses.log` → `journald`. Ngoài ra, đánh số hình của báo cáo gốc bị nhảy (thiếu hình 15) và nhiều chú thích bị lặp; trong báo cáo này các hình được đánh số liên tục với chú thích cụ thể.

## Kết luận

Trong bài lab đã:

- triển khai máy ảo WazuhServer (Wazuh all-in-one) trong VMware Workstation;
- xác định tệp chứa mật khẩu mặc định – `wazuh-passwords.txt` trong archive `wazuh-install-files.tar`; mật khẩu ban đầu của `admin` là `hL30C+vP1z.wX?zq51n3xg7wGUY8A.a1`;
- đổi mật khẩu `admin` thành `itmoSmuib?123` bằng `wazuh-passwords-tool.sh` và đăng nhập Wazuh dashboard thành công với mật khẩu mới;
- làm quen với các mục Status và Logs của Server management;
- xác định 3 nguồn log mà Wazuh thu thập trên máy chủ (a–z): `active-responses.log`, `dpkg.log`, `journald`.

Wazuh server đã sẵn sàng để kết nối agent từ các máy Windows (Lab 2) và Linux (Lab 3).

## Tài liệu tham khảo

1. Wazuh documentation. Quickstart. – <https://documentation.wazuh.com/current/quickstart.html>
2. Wazuh documentation. Password management. – <https://documentation.wazuh.com/current/user-manual/user-administration/password-management.html>
3. Wazuh documentation. Local configuration (ossec.conf): localfile. – <https://documentation.wazuh.com/current/user-manual/reference/ossec-conf/localfile.html>
4. Đề bài (tiếng Nga và tiếng Việt): [`docs/Assignment_Lab_1_RU-VI.docx`](docs/Assignment_Lab_1_RU-VI.docx); báo cáo gốc tiếng Nga: [`docs/Lab_1_Report_RU.pdf`](docs/Lab_1_Report_RU.pdf).

# Lab 3 – Cấu hình audit bảo mật trên Linux và kết nối với SIEM

## Mục tiêu và nhiệm vụ

**Mục tiêu:** hình thành kỹ năng thực hành làm việc với sự kiện bảo mật (security events) trong hệ điều hành Linux.

**Mô tả:** cấu hình hệ thống audit bảo mật trên Linux và kết nối máy này làm nguồn sự kiện (event source) cho SIEM Wazuh.

Nhiệm vụ theo đề bài:

1. Cài đặt image hệ điều hành Linux được cung cấp (Ubuntu 22.04 Desktop).
2. Tải và cài đặt tiện ích AuditD.
3. Tải rule cho AuditD từ GitHub (Neo23x0 `audit.rules`) và áp dụng.
4. Dùng lệnh `sudo tail /var/log/audit/audit.log` kiểm tra sự kiện trong nhật ký của AuditD.
5. Cài đặt Wazuh agent trên host Linux (Ubuntu 22.04 Desktop), khởi động và kiểm tra agent xuất hiện trong SIEM.
6. Bổ sung vào cấu hình của Wazuh agent việc gửi sự kiện từ nhật ký AuditD tới SIEM.

## Môi trường thực hiện

| Thành phần | Giá trị |
|---|---|
| Endpoint | Ubuntu 22.04.4 LTS Desktop trên VMware Workstation, hostname `chu-virtual-machine` |
| AuditD | gói `auditd`, `audispd-plugins` 1:3.0.7-1build1, bộ rule Neo23x0 |
| Wazuh server | `192.168.31.106` |
| Wazuh agent | 4.14.0 (gói DEB amd64), tên `UBU-AGNT`, nhóm `default`, ID `002`, IP `172.16.103.136` |

## 1. Cài đặt Ubuntu 22.04 Desktop

Cài Ubuntu 22.04.4 LTS Desktop lên máy ảo VMware Workstation (hình 1).

![Hình 1 – Thông tin hệ thống: Ubuntu 22.04.4 LTS](images/fig01_ubuntu_about.png)

*Hình 1 – Thông tin hệ thống: Ubuntu 22.04.4 LTS*

## 2. Cài đặt AuditD

**Linux Audit system** gồm phân hệ audit trong kernel – ghi lại system call và truy cập tệp theo rule – và các công cụ ở user space: daemon `auditd` ghi bản ghi vào `/var/log/audit/audit.log`, `auditctl` quản lý rule đang hoạt động, `augenrules` gộp các tệp trong `/etc/audit/rules.d/` thành `/etc/audit/audit.rules`, `ausearch`/`aureport` tra cứu và thống kê nhật ký.

Cài đặt và bật dịch vụ (hình 2, hình 3):

```bash
sudo apt update
sudo apt install -y auditd audispd-plugins
sudo systemctl enable auditd
sudo systemctl start auditd
sudo systemctl status auditd
```

Dịch vụ `auditd` ở trạng thái **active (running)** từ 00:18:43 MSK ngày 15/11/2025; `augenrules` đã nạp cấu hình kernel (enabled 1, failure 1, backlog_limit 8192).

![Hình 2 – Cài đặt auditd và audispd-plugins](images/fig02_install_auditd.png)

*Hình 2 – Cài đặt auditd và audispd-plugins*

![Hình 3 – Bật và khởi động dịch vụ auditd](images/fig03_auditd_service.png)

*Hình 3 – Bật và khởi động dịch vụ auditd*

## 3. Áp dụng rule AuditD từ GitHub

Bộ rule **Neo23x0/auditd** tổng hợp các rule audit hướng tới phát hiện tấn công (detection); mỗi rule gắn một key (`-k`) để nhận diện sự kiện. Tải `audit.rules` vào `/etc/audit/rules.d/`, nạp lại và kiểm tra rule đang hoạt động (hình 4):

```bash
sudo wget -O /etc/audit/rules.d/audit.rules https://raw.githubusercontent.com/Neo23x0/auditd/master/audit.rules
sudo systemctl restart auditd.service     # hoặc: sudo augenrules --load
sudo auditctl -l
```

![Hình 4 – Danh sách rule Neo23x0 đang hoạt động (auditctl -l)](images/fig04_auditctl_rules.png)

*Hình 4 – Danh sách rule Neo23x0 đang hoạt động (auditctl -l)*

Một số dạng rule trong hình 4:

| Rule | Ý nghĩa |
|---|---|
| `-w /var/log/audit -p rwa -k auditlog` | watch thư mục nhật ký audit: đọc (`r`), ghi (`w`), đổi thuộc tính (`a`) |
| `-w /etc/audit -p wa -k auditconfig` | thay đổi cấu hình audit |
| `-w /sbin/auditctl -p x -k audittools` | thực thi công cụ audit (`x`) |
| `-a always,exit -F arch=b64 -S init_module,delete_module,finit_module … -k modules` | system call nạp/gỡ kernel module |
| `-a never,exit -F arch=b64 -S all -F exe=/usr/bin/vmtoolsd` | loại trừ nhiễu từ VMware Tools |

## 4. Kiểm tra nhật ký AuditD

Chạy `sudo tail /var/log/audit/audit.log` (hình 5). Nhật ký chứa các bản ghi `SYSCALL`, `EXECVE`, `PATH`, `PROCTITLE` của chính lệnh `tail`, gắn các key của Neo23x0:

- `key="rootcmd"` – lệnh chạy với quyền root (`euid=0`) bởi người dùng đăng nhập thường (`auid=1000`, `AUID="sun"`);
- `key="auditlog"` – truy cập tệp `/var/log/audit/audit.log` (syscall `openat`).

Trường `auid` (audit/login UID) giữ danh tính người đăng nhập ban đầu kể cả sau `sudo`, nhờ đó truy vết được ai thực sự thực hiện hành động. Như vậy AuditD với bộ rule Neo23x0 đã hoạt động.

![Hình 5 – Bản ghi trong /var/log/audit/audit.log](images/fig05_audit_log_tail.png)

*Hình 5 – Bản ghi trong /var/log/audit/audit.log*

> **Lưu ý:** hình 4–5 được chụp trên một VM Ubuntu 22.04 khác của nhóm (hostname `Ubuntu`), các hình còn lại chụp trên `chu-virtual-machine` – host đã kết nối với Wazuh. Khi làm lại nên chụp toàn bộ trên cùng một host.

## 5. Cài đặt Wazuh agent

Trên Wazuh dashboard chọn **Deploy new agent** → gói **Linux – DEB amd64** (hình 6), nhập địa chỉ Wazuh server `192.168.31.106`, tên agent `UBU-AGNT` và nhóm `default` (hình 7). Dashboard sinh lệnh cài đặt và khởi động agent (hình 8):

```bash
wget https://packages.wazuh.com/4.x/apt/pool/main/w/wazuh-agent/wazuh-agent_4.14.0-1_amd64.deb && sudo WAZUH_MANAGER='192.168.31.106' WAZUH_AGENT_GROUP='default' WAZUH_AGENT_NAME='UBU-AGNT' dpkg -i ./wazuh-agent_4.14.0-1_amd64.deb
sudo systemctl daemon-reload
sudo systemctl enable wazuh-agent
sudo systemctl start wazuh-agent
```

![Hình 6 – Chọn gói cài đặt Linux DEB amd64](images/fig06_deploy_agent_linux_package.png)

*Hình 6 – Chọn gói cài đặt Linux DEB amd64*

![Hình 7 – Địa chỉ Wazuh server, tên và nhóm của agent](images/fig07_deploy_agent_server_address.png)

*Hình 7 – Địa chỉ Wazuh server, tên và nhóm của agent*

![Hình 8 – Lệnh tải, cài đặt và khởi động agent](images/fig08_deploy_agent_commands.png)

*Hình 8 – Lệnh tải, cài đặt và khởi động agent*

Sau khi chạy các lệnh, dịch vụ `wazuh-agent` ở trạng thái **active (running)** từ 09:49:01 MSK ngày 15/11/2025 (hình 9). Trên dashboard xuất hiện agent `002` – `UBU-AGNT` (IP `172.16.103.136`, Ubuntu 22.04.4 LTS, phiên bản 4.14.0) ở trạng thái **active**; agent `WIN` của Lab 2 lúc chụp ở trạng thái *disconnected* (hình 10).

![Hình 9 – Cài đặt và khởi động wazuh-agent trên Ubuntu](images/fig09_install_agent_terminal.png)

*Hình 9 – Cài đặt và khởi động wazuh-agent trên Ubuntu*

![Hình 10 – Danh sách agent: UBU-AGNT ở trạng thái active](images/fig10_agents_list.png)

*Hình 10 – Danh sách agent: UBU-AGNT ở trạng thái active*

## 6. Gửi nhật ký AuditD tới SIEM

Bổ sung vào `/var/ossec/etc/ossec.conf` của agent (bên trong `<ossec_config>`) khối `<localfile>` – tệp [`config/agent_localfile_auditd.xml`](config/agent_localfile_auditd.xml) – rồi khởi động lại agent:

```xml
<localfile>
  <location>/var/log/audit/audit.log</location>
  <log_format>audit</log_format>
</localfile>
```

```bash
sudo nano /var/ossec/etc/ossec.conf
sudo systemctl restart wazuh-agent
```

`log_format` `audit` cho biết tệp có định dạng của Linux Audit: Wazuh gom các dòng có cùng định danh sự kiện `msg=audit(<thời điểm>:<số thứ tự>)` thành một sự kiện và giải mã bằng decoder `auditd` (các trường `audit.type`, `audit.key`, `audit.exe`, `audit.auid`…).

> Theo tài liệu Wazuh, nếu gói audit đã có trên máy **trước** khi cài Wazuh agent thì khối này được thêm vào cấu hình mặc định. Ở đây auditd được cài lúc 00:18 và agent lúc 09:49 ngày 15/11/2025, nên cần kiểm tra `ossec.conf` để tránh khai báo trùng.

Để tạo sự kiện kiểm tra, chạy `sudo ls /root` và `sudo passwd` (đổi mật khẩu root) (hình 11). Trên Wazuh dashboard xuất hiện các alert của agent `UBU-AGNT` (index `wazuh-alerts-4.x-2025.11.16`):

- người dùng `chu` chạy `sudo` lệnh `/usr/bin/ls /root` (decoder `sudo`, *First time user executed the sudo command*) (hình 12);
- `sudo` lệnh `/usr/bin/passwd` (hình 13);
- PAM ghi nhận `password changed for root` (decoder `pam`) (hình 14).

![Hình 11 – Tạo sự kiện: sudo ls /root và sudo passwd](images/fig11_generate_events.png)

*Hình 11 – Tạo sự kiện: sudo ls /root và sudo passwd*

![Hình 12 – Alert: sudo /usr/bin/ls /root](images/fig12_event_sudo_ls.png)

*Hình 12 – Alert: sudo /usr/bin/ls /root*

![Hình 13 – Alert: sudo /usr/bin/passwd](images/fig13_event_sudo_passwd.png)

*Hình 13 – Alert: sudo /usr/bin/passwd*

![Hình 14 – Alert: PAM password changed for root](images/fig14_event_pam_password_changed.png)

*Hình 14 – Alert: PAM password changed for root*

> **Sửa so với báo cáo gốc – minh chứng chưa đúng nguồn.** Cả ba alert ở hình 12–14 đều có `location: journald` và decoder `sudo`/`pam`: chúng đến từ systemd journal chứ không phải từ `/var/log/audit/audit.log`. Các alert này chứng minh agent hoạt động và gửi log hệ thống, nhưng **chưa** chứng minh việc chuyển nhật ký AuditD. Minh chứng đúng là sự kiện có `location: /var/log/audit/audit.log` (decoder `auditd`, các trường `data.audit.*`).

Nguyên nhân thường gặp khiến sự kiện của AuditD không hiện thành alert: bộ rule có sẵn của Wazuh cho audit (`/var/ossec/ruleset/rules/0365-auditd_rules.xml`) xác định loại sự kiện watch/syscall qua CDB list `/var/ossec/etc/lists/audit-keys`, mặc định chỉ có các key `audit-wazuh-w`, `audit-wazuh-r`, `audit-wazuh-a`, `audit-wazuh-x`, `audit-wazuh-c` (ánh xạ tới write, read, attribute, execute, command). Các key của Neo23x0 (`rootcmd`, `auditlog`, `modules`, …) không có trong danh sách nên nhiều sự kiện chỉ khớp rule level 0 và không được lưu vào `wazuh-alerts-*`.

Cách kiểm tra và khắc phục:

```bash
# 1) Trên agent: logcollector có đọc audit.log không
sudo grep -i "audit.log" /var/ossec/logs/ossec.log

# 2) Trên agent: tạo sự kiện với key mặc định của Wazuh
sudo touch /tmp/wazuh-test
sudo auditctl -w /tmp/wazuh-test -p wa -k audit-wazuh-w
echo test | sudo tee -a /tmp/wazuh-test

# 3) Trên Wazuh server: ánh xạ key của Neo23x0 vào CDB list rồi khởi động lại manager
echo "rootcmd:command" | sudo tee -a /var/ossec/etc/lists/audit-keys
sudo systemctl restart wazuh-manager
```

Sau đó lọc trên Discover: `agent.name: "UBU-AGNT" and location: "/var/log/audit/audit.log"`.

## Kết luận

Trong bài lab đã:

- cài đặt Ubuntu 22.04.4 LTS, AuditD và bộ rule Neo23x0; nhật ký `/var/log/audit/audit.log` ghi các sự kiện có key `rootcmd`, `auditlog`;
- cài Wazuh agent 4.14.0, agent `UBU-AGNT` kết nối thành công tới Wazuh server;
- cấu hình agent đọc `/var/log/audit/audit.log` với `log_format` `audit`; các hành động `sudo` và đổi mật khẩu đã hiển thị trên Wazuh dashboard.

Các alert trong báo cáo đến từ `journald`; để hoàn thiện cần bổ sung minh chứng sự kiện có `location: /var/log/audit/audit.log` và ánh xạ key của Neo23x0 vào CDB list `audit-keys` như hướng dẫn ở mục 6.

## Tài liệu tham khảo

1. Neo23x0. auditd – Best Practice Auditd Configuration (GitHub). – <https://github.com/Neo23x0/auditd>
2. Wazuh documentation. Monitoring system calls: Configuration. – <https://documentation.wazuh.com/current/user-manual/capabilities/system-calls-monitoring/audit-configuration.html>
3. Wazuh documentation. Deploying Wazuh agents on Linux endpoints. – <https://documentation.wazuh.com/current/installation-guide/wazuh-agent/wazuh-agent-package-linux.html>
4. Wazuh documentation. Local configuration (ossec.conf): localfile. – <https://documentation.wazuh.com/current/user-manual/reference/ossec-conf/localfile.html>
5. Linux Audit documentation (linux-audit/audit-documentation). – <https://github.com/linux-audit/audit-documentation>
6. Gupta R. Security Monitoring with Wazuh: A hands-on guide to effective enterprise security using real-life use cases in Wazuh. – Packt Publishing, 2024. – ISBN 978-1-83763-215-2.
7. Báo cáo gốc tiếng Nga: [`docs/Lab_3_Report_RU.pdf`](docs/Lab_3_Report_RU.pdf).

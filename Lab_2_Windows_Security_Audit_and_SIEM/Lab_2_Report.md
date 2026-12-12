# Lab 2 – Cấu hình audit bảo mật trên Windows và kết nối với SIEM

## Mục tiêu và nhiệm vụ

**Mục tiêu:** hình thành kỹ năng thực hành làm việc với sự kiện bảo mật (security events) trong hệ điều hành Windows.

**Mô tả:** cấu hình audit bảo mật trên Windows và kết nối máy này làm nguồn sự kiện (event source) cho SIEM Wazuh.

Nhiệm vụ theo đề bài:

1. Triển khai VM Windows 10 được cung cấp hoặc tự cài đặt hệ điều hành.
2. Tải tiện ích Sysmon từ trang chính thức của Microsoft và cài đặt.
3. Tải cấu hình cho Sysmon từ GitHub (SwiftOnSecurity `sysmonconfig-export.xml`) và áp dụng.
4. Dùng Event Viewer kiểm tra trong nhật ký tương ứng rằng sự kiện của Sysmon được ghi nhận.
5. Dùng Local Security Policy bật audit theo dõi tiến trình (Audit process tracking) với tham số Success và Failure.
6. Dùng Local Group Policy Editor cấu hình chính sách Audit Process Creation: bật ghi command line vào sự kiện tạo tiến trình (trạng thái Enabled).
7. Cài đặt Wazuh agent trên máy Windows, khởi động và kiểm tra agent xuất hiện trong SIEM.
8. Bổ sung vào cấu hình của Wazuh agent việc gửi tới SIEM các sự kiện của nhật ký Security với Event ID 4688 và nhật ký Sysmon với Event ID 1 và 3.

## Môi trường thực hiện

| Thành phần | Giá trị |
|---|---|
| Endpoint | Windows Server 2022 Datacenter Evaluation (21H2, build 20348.587) trên VMware Workstation, hostname `WIN-4JTE6PK37KL` |
| Sysmon | v15.15 (`Sysmon64.exe`), cấu hình SwiftOnSecurity `sysmonconfig-export.xml` |
| Wazuh server | `192.168.31.106` |
| Wazuh agent | 4.14.0, tên `WIN`, nhóm `default`, ID `001`, IP `172.16.103.129` |

## 1. Hệ điều hành của endpoint

Đề bài cho phép dùng VM Windows 10 được cung cấp hoặc tự cài hệ điều hành; nhóm dùng **Windows Server 2022 Datacenter Evaluation** chạy trên VMware Workstation (hình 1). Các bước bên dưới giống nhau cho Windows 10/11 và Windows Server.

![Hình 1 – Thông tin hệ thống: Windows Server 2022 Datacenter Evaluation](images/fig01_windows_server_2022_about.png)

*Hình 1 – Thông tin hệ thống: Windows Server 2022 Datacenter Evaluation*

> **Sửa so với báo cáo gốc:** tiêu đề các mục và kết luận của báo cáo gốc ghi «Windows 10», trong khi toàn bộ ảnh chụp là Windows Server 2022; báo cáo này ghi đúng hệ điều hành thực tế.

## 2. Cài đặt Sysmon

**Sysmon** (System Monitor, bộ Sysinternals của Microsoft) gồm một Windows service và một driver, ghi hoạt động của hệ thống – tạo tiến trình, kết nối mạng, tạo tệp, thay đổi registry, truy vấn DNS… – vào kênh nhật ký `Microsoft-Windows-Sysmon/Operational` và tiếp tục hoạt động sau khi khởi động lại.

Tải Sysmon từ Microsoft Learn (Sysinternals), giải nén và cài bằng PowerShell với quyền Administrator (hình 2), sau đó kiểm tra dịch vụ `Sysmon64` đang ở trạng thái RUNNING (hình 3):

```powershell
.\Sysmon64.exe -accepteula -i
sc.exe query Sysmon64
```

`-accepteula` – chấp nhận giấy phép, `-i` – cài đặt service và driver.

![Hình 2 – Cài đặt Sysmon v15.15](images/fig02_sysmon_install.png)

*Hình 2 – Cài đặt Sysmon v15.15*

![Hình 3 – Dịch vụ Sysmon64 ở trạng thái RUNNING](images/fig03_sysmon_service_running.png)

*Hình 3 – Dịch vụ Sysmon64 ở trạng thái RUNNING*

## 3. Áp dụng cấu hình Sysmon từ GitHub

Bộ cấu hình cộng đồng **SwiftOnSecurity sysmon-config** (`sysmonconfig-export.xml`) chọn lọc các sự kiện có giá trị cho giám sát và loại bỏ nhiễu. Tải tệp từ GitHub về thư mục chứa Sysmon và áp dụng (hình 4), sau đó xem cấu hình đang chạy (hình 5):

```powershell
# tải tệp cấu hình (hoặc tải bằng trình duyệt)
Invoke-WebRequest -Uri https://raw.githubusercontent.com/SwiftOnSecurity/sysmon-config/master/sysmonconfig-export.xml -OutFile sysmonconfig-export.xml
.\Sysmon64.exe -c sysmonconfig-export.xml   # áp dụng cấu hình
.\Sysmon64.exe -c                           # in cấu hình hiện tại
```

Sysmon báo tệp cấu hình dùng schema 4.50, Sysmon hỗ trợ schema 4.90, cấu hình hợp lệ và đã được cập nhật (*Configuration file validated. Configuration updated.*).

![Hình 4 – Áp dụng cấu hình sysmonconfig-export.xml](images/fig04_sysmon_apply_config.png)

*Hình 4 – Áp dụng cấu hình sysmonconfig-export.xml*

![Hình 5 – Cấu hình Sysmon đang hoạt động](images/fig05_sysmon_current_config.png)

*Hình 5 – Cấu hình Sysmon đang hoạt động*

## 4. Kiểm tra sự kiện Sysmon trong Event Viewer

Mở Event Viewer (Control Panel → System and Security → Administrative Tools → Event Viewer, hoặc lệnh `eventvwr.msc`) (hình 6) và vào **Applications and Services Logs → Microsoft → Windows → Sysmon → Operational**. Nhật ký có các sự kiện từ nguồn Sysmon với Event ID 1, 11, 13, 22 (hình 7) – Sysmon đã được cài đặt và cấu hình đúng.

![Hình 6 – Event Viewer](images/fig06_event_viewer_overview.png)

*Hình 6 – Event Viewer*

![Hình 7 – Nhật ký Microsoft-Windows-Sysmon/Operational](images/fig07_sysmon_operational_log.png)

*Hình 7 – Nhật ký Microsoft-Windows-Sysmon/Operational*

| Event ID | Loại sự kiện Sysmon |
|---|---|
| 1 | Process creation – tạo tiến trình |
| 3 | Network connection – tiến trình mở kết nối mạng |
| 11 | FileCreate – tạo tệp |
| 13 | RegistryEvent (Value Set) – ghi giá trị registry |
| 22 | DNSEvent – truy vấn DNS |

## 5. Bật audit theo dõi tiến trình (Audit process tracking)

Mở Local Security Policy (`secpol.msc`) (hình 8) → **Security Settings → Local Policies → Audit Policy → Audit process tracking**, chọn **Success** và **Failure** (hình 9). Chính sách chuyển sang trạng thái «Success, Failure» (hình 10).

![Hình 8 – Local Security Policy](images/fig08_local_security_policy.png)

*Hình 8 – Local Security Policy*

![Hình 9 – Audit process tracking: chọn Success và Failure](images/fig09_audit_process_tracking_properties.png)

*Hình 9 – Audit process tracking: chọn Success và Failure*

![Hình 10 – Audit process tracking ở trạng thái Success, Failure](images/fig10_audit_process_tracking_enabled.png)

*Hình 10 – Audit process tracking ở trạng thái Success, Failure*

Chính sách cơ bản (basic audit policy) «Audit process tracking» tương ứng với các subcategory của nhóm **Detailed Tracking** trong advanced audit policy. Kiểm tra bằng lệnh:

```cmd
auditpol /get /category:"Detailed Tracking"
```

Tất cả subcategory – Process Creation, Process Termination, DPAPI Activity, RPC Events, Plug and Play Events, Token Right Adjusted Events – đều ở trạng thái **Success and Failure** (hình 11). Subcategory **Process Creation** sinh sự kiện **4688** (*A new process has been created*); theo Microsoft, subcategory này không có sự kiện Failure, nên tùy chọn Failure được bật theo yêu cầu đề bài nhưng không sinh thêm sự kiện.

![Hình 11 – auditpol: các subcategory của Detailed Tracking](images/fig11_auditpol_detailed_tracking.png)

*Hình 11 – auditpol: các subcategory của Detailed Tracking*

> **Ghi chú:** khi máy đã dùng advanced audit policy, các thiết lập basic có thể bị bỏ qua. Khi đó bật trực tiếp subcategory cần thiết: `auditpol /set /subcategory:"Process Creation" /success:enable /failure:enable`.

## 6. Ghi command line vào sự kiện tạo tiến trình

Mở Local Group Policy Editor (`gpedit.msc`) → **Computer Configuration → Administrative Templates → System → Audit Process Creation**. Chính sách **Include command line in process creation events** mặc định ở trạng thái *Not configured* (hình 12); chuyển sang **Enabled** (hình 13) và áp dụng ngay bằng `gpupdate /force` (hình 14).

![Hình 12 – Audit Process Creation trong Local Group Policy Editor](images/fig12_gpedit_audit_process_creation.png)

*Hình 12 – Audit Process Creation trong Local Group Policy Editor*

![Hình 13 – Bật Include command line in process creation events](images/fig13_include_command_line_enabled.png)

*Hình 13 – Bật Include command line in process creation events*

![Hình 14 – Áp dụng chính sách bằng gpupdate /force](images/fig14_gpupdate_force.png)

*Hình 14 – Áp dụng chính sách bằng gpupdate /force*

Kiểm tra: trong nhật ký **Security**, sự kiện **4688** đã có trường **Process Command Line**. Ví dụ, khi mở Event Viewer từ Explorer, sự kiện ghi tiến trình mới `C:\Windows\System32\mmc.exe`, tiến trình cha `C:\Windows\explorer.exe` và command line `"C:\Windows\system32\mmc.exe" "C:\Windows\system32\eventvwr.msc" /s` (hình 15).

![Hình 15 – Sự kiện 4688 có trường Process Command Line](images/fig15_event_4688_command_line.png)

*Hình 15 – Sự kiện 4688 có trường Process Command Line*

> **Lưu ý:** command line có thể chứa dữ liệu nhạy cảm (ví dụ mật khẩu truyền qua tham số), và mọi người dùng có quyền đọc nhật ký Security đều xem được – cần giới hạn quyền đọc nhật ký này.

## 7. Cài đặt Wazuh agent

Trên Wazuh dashboard, trang Agents chưa có agent nào; chọn **Deploy new agent** (hình 16). Chọn gói **Windows – MSI 32/64 bits** (hình 17), nhập địa chỉ Wazuh server `192.168.31.106`, tên agent `WIN` và nhóm `default` (hình 18). Dashboard sinh lệnh cài đặt cho PowerShell (hình 19):

```powershell
Invoke-WebRequest -Uri https://packages.wazuh.com/4.x/windows/wazuh-agent-4.14.0-1.msi -OutFile $env:tmp\wazuh-agent; msiexec.exe /i $env:tmp\wazuh-agent /q WAZUH_MANAGER='192.168.31.106' WAZUH_AGENT_GROUP='default' WAZUH_AGENT_NAME='WIN'
NET START Wazuh
```

Các biến khi cài MSI: `WAZUH_MANAGER` – địa chỉ Wazuh server mà agent kết nối, `WAZUH_AGENT_GROUP` – nhóm agent (nhận cấu hình tập trung `agent.conf` của nhóm), `WAZUH_AGENT_NAME` – tên agent (mặc định là tên máy).

![Hình 16 – Agents summary: chưa có agent, nút Deploy new agent](images/fig16_agents_summary_no_agents.png)

*Hình 16 – Agents summary: chưa có agent, nút Deploy new agent*

![Hình 17 – Chọn gói cài đặt Windows MSI](images/fig17_deploy_agent_windows_package.png)

*Hình 17 – Chọn gói cài đặt Windows MSI*

![Hình 18 – Địa chỉ Wazuh server, tên và nhóm của agent](images/fig18_deploy_agent_server_address.png)

*Hình 18 – Địa chỉ Wazuh server, tên và nhóm của agent*

![Hình 19 – Lệnh tải, cài đặt và khởi động agent](images/fig19_deploy_agent_commands.png)

*Hình 19 – Lệnh tải, cài đặt và khởi động agent*

Chạy lệnh trong PowerShell với quyền Administrator; `net start Wazuh` báo dịch vụ đã chạy sẵn vì bộ cài MSI tự khởi động agent khi có `WAZUH_MANAGER` (hình 20). Agent `001` – `WIN` (IP `172.16.103.129`, Windows Server 2022, phiên bản 4.14.0) xuất hiện trên dashboard ở trạng thái **active** (hình 21).

![Hình 20 – Cài đặt Wazuh agent trong PowerShell](images/fig20_install_agent_powershell.png)

*Hình 20 – Cài đặt Wazuh agent trong PowerShell*

![Hình 21 – Agent WIN ở trạng thái active](images/fig21_agent_active.png)

*Hình 21 – Agent WIN ở trạng thái active*

## 8. Gửi sự kiện 4688 và Sysmon 1, 3 tới SIEM

Bổ sung vào `C:\Program Files (x86)\ossec-agent\ossec.conf` (bên trong `<ossec_config>`) hai khối `<localfile>` – tệp [`config/agent_localfile_windows.xml`](config/agent_localfile_windows.xml):

```xml
<localfile>
  <location>Security</location>
  <log_format>eventchannel</log_format>
  <query>Event/System[EventID=4688]</query>
</localfile>

<localfile>
  <location>Microsoft-Windows-Sysmon/Operational</location>
  <log_format>eventchannel</log_format>
  <query>Event/System[EventID=1 or EventID=3]</query>
</localfile>
```

- `<location>` – tên kênh (channel) của Windows Event Log;
- `<log_format>eventchannel</log_format>` – đọc sự kiện qua Windows Event Channel API;
- `<query>` – bộ lọc XPath theo Event ID.

Khởi động lại agent để áp dụng cấu hình:

```cmd
net stop WazuhSvc
net start WazuhSvc
```

| Event ID | Kênh | Ý nghĩa |
|---|---|---|
| 4688 | Security | A new process has been created – kèm Process Command Line nhờ chính sách ở mục 6 |
| 1 | Microsoft-Windows-Sysmon/Operational | Process creation – image, command line, hash, tiến trình cha… |
| 3 | Microsoft-Windows-Sysmon/Operational | Network connection – tiến trình, địa chỉ và cổng nguồn/đích |

> **Lưu ý cấu hình:** `ossec.conf` mặc định của agent Windows đã có một khối `<localfile>` cho kênh `Security` với query loại trừ một số Event ID gây nhiễu (5145, 5156, 5447, …) nhưng không loại 4688, nên 4688 vốn đã được thu thập. Thêm khối thứ hai cho cùng kênh có thể làm một sự kiện được gửi hai lần; gọn hơn là chỉ giữ một khối cho `Security`. Kênh Sysmon thì không có trong cấu hình mặc định nên khối thứ hai là bắt buộc.

### 8.1. Kiểm tra Event ID 4688

Chạy `notepad.exe` từ PowerShell (hình 22). Trong Event Viewer, lọc nhật ký Security theo Event ID 4688 (1 525 sự kiện) thấy sự kiện tạo `notepad.exe` lúc 7:44:15 PM ngày 14/11/2025 (hình 23). Trên Wazuh dashboard, alert tương ứng của agent `WIN` có `data.win.system.channel: Security`, `data.win.system.eventID: 4688`, `data.win.eventdata.newProcessName: C:\Windows\System32\notepad.exe`, `data.win.eventdata.parentProcessName: …\powershell.exe` và `data.win.eventdata.commandLine` chứa `notepad.exe` (hình 24).

![Hình 22 – Chạy notepad.exe từ PowerShell](images/fig22_run_notepad.png)

*Hình 22 – Chạy notepad.exe từ PowerShell*

![Hình 23 – Sự kiện 4688 của notepad.exe trong Event Viewer](images/fig23_event_4688_event_viewer.png)

*Hình 23 – Sự kiện 4688 của notepad.exe trong Event Viewer*

![Hình 24 – Sự kiện 4688 trên Wazuh dashboard](images/fig24_event_4688_wazuh.png)

*Hình 24 – Sự kiện 4688 trên Wazuh dashboard*

### 8.2. Kiểm tra Sysmon Event ID 1

Chạy `powershell -Command "Get-Process"` (hình 25). Trong kênh Sysmon/Operational lọc theo Event ID 1 (2 765 sự kiện) thấy sự kiện tạo tiến trình lúc 7:56:18 PM (hình 26). Trên Wazuh dashboard, alert thuộc index `wazuh-alerts-4.x-2025.11.14` của agent `001`/`WIN` có `data.win.eventdata.commandLine` là `"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe" -Command Get-Process` (hình 27), `data.win.system.channel: Microsoft-Windows-Sysmon/Operational`, `data.win.system.eventID: 1` và `data.win.eventdata.utcTime: 2025-11-14 16:56:18.959` (hình 28) – 16:56:18 UTC tương ứng 19:56:18 giờ Moskva (UTC+3), khớp với thời điểm trong Event Viewer.

![Hình 25 – Chạy powershell -Command "Get-Process"](images/fig25_run_get_process.png)

*Hình 25 – Chạy powershell -Command "Get-Process"*

![Hình 26 – Sysmon Event ID 1 trong Event Viewer](images/fig26_sysmon_event1_event_viewer.png)

*Hình 26 – Sysmon Event ID 1 trong Event Viewer*

![Hình 27 – Sysmon Event ID 1 trên Wazuh dashboard: agent và command line](images/fig27_sysmon_event1_wazuh.png)

*Hình 27 – Sysmon Event ID 1 trên Wazuh dashboard: agent và command line*

![Hình 28 – Sysmon Event ID 1 trên Wazuh dashboard: channel, eventID, utcTime](images/fig28_sysmon_event1_wazuh_fields.png)

*Hình 28 – Sysmon Event ID 1 trên Wazuh dashboard: channel, eventID, utcTime*

> **Chưa có minh chứng cho Sysmon Event ID 3.** Cấu hình đã gửi cả Event ID 3 nhưng báo cáo gốc chỉ kiểm tra Event ID 1. Cấu hình SwiftOnSecurity chỉ ghi Network connection của một số tiến trình và cổng (trong đó có `powershell.exe`), nên có thể tạo sự kiện bằng `powershell -Command "Invoke-WebRequest https://example.com -UseBasicParsing"`, xem Event ID 3 trong Event Viewer rồi tìm trên Wazuh dashboard với `data.win.system.eventID: 3`. Index `wazuh-alerts-*` chỉ chứa các sự kiện khớp rule có level từ 3 trở lên; nếu sự kiện không sinh alert, cần bật lưu toàn bộ sự kiện (`<logall_json>yes</logall_json>` trên Wazuh server và archives trong Filebeat) rồi tìm trong `wazuh-archives-*`.

## Kết luận

Trong bài lab đã:

- cài đặt Sysmon v15.15 với cấu hình SwiftOnSecurity và kiểm tra sự kiện trong kênh `Microsoft-Windows-Sysmon/Operational`;
- bật audit Process Creation (Success, Failure) và ghi command line vào sự kiện 4688;
- cài Wazuh agent 4.14.0 trên Windows Server 2022, agent `WIN` kết nối thành công tới Wazuh server;
- cấu hình agent gửi sự kiện Security 4688 và Sysmon 1, 3; sự kiện 4688 (`notepad.exe`) và Sysmon 1 (`powershell -Command Get-Process`) đã hiển thị trên Wazuh dashboard với đầy đủ command line.

Máy Windows đã trở thành nguồn sự kiện cho SIEM, cho phép theo dõi việc tạo tiến trình và các lệnh được thực thi trên host. Cần bổ sung minh chứng cho Sysmon Event ID 3 như đã nêu ở mục 8.2.

## Tài liệu tham khảo

1. Microsoft Learn. Sysmon v15 (Sysinternals). – <https://learn.microsoft.com/en-us/sysinternals/downloads/sysmon>
2. SwiftOnSecurity. sysmon-config (GitHub). – <https://github.com/SwiftOnSecurity/sysmon-config>
3. Microsoft Learn. Command line process auditing. – <https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/component-updates/command-line-process-auditing>
4. Microsoft Learn. 4688(S): A new process has been created. – <https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/event-4688>
5. Wazuh documentation. Deploying Wazuh agents on Windows endpoints. – <https://documentation.wazuh.com/current/installation-guide/wazuh-agent/wazuh-agent-package-windows.html>
6. Wazuh documentation. Local configuration (ossec.conf): localfile. – <https://documentation.wazuh.com/current/user-manual/reference/ossec-conf/localfile.html>
7. Gupta R. Security Monitoring with Wazuh: A hands-on guide to effective enterprise security using real-life use cases in Wazuh. – Packt Publishing, 2024. – ISBN 978-1-83763-215-2.
8. Báo cáo gốc tiếng Nga: [`docs/Lab_2_Report_RU.pdf`](docs/Lab_2_Report_RU.pdf).

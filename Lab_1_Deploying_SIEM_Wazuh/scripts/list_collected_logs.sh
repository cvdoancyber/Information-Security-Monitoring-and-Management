#!/bin/bash
# Liệt kê các nguồn log mà Wazuh thu thập trên chính máy chủ Wazuh, sắp xếp a–z theo tên tệp.
# Cách làm: lấy giá trị <location> của các khối <localfile> trong các tệp *.conf
# dưới /var/ossec/etc (ossec.conf, ...), bỏ khoảng trắng hai đầu, sắp xếp không phân biệt
# hoa thường theo phần tên sau dấu "/" cuối cùng, rồi đánh số thứ tự.
#
# Chạy trên Wazuh server:  sudo bash list_collected_logs.sh

sudo find /var/ossec/etc -maxdepth 2 -type f -name '*.conf' \
    -exec sed -n 's/.*<location>\(.*\)<\/location>.*/\1/p' {} \; \
  | sed 's/^[[:space:]]\+//; s/[[:space:]]\+$//' \
  | awk '{k=$0; sub(".*/","",k); print tolower(k) "\t" $0}' \
  | sort -f | cut -f2 | nl -w1 -s'. '

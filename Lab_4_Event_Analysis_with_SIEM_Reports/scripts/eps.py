#!/usr/bin/env python3
"""Tính EPS (Events Per Second) của một agent từ tệp CSV xuất từ Wazuh Discover.

EPS trung bình = số sự kiện trong khoảng [start, end) / độ dài khoảng (giây).
Chỉ dùng thư viện chuẩn; tùy chọn --plot cần matplotlib.

Ví dụ:
    python3 eps.py ../data/report.csv
    python3 eps.py ../data/report.csv --agent windows10victim \
        --start "Dec 13 2025 @ 06:46:45.000" --end "Dec 13 2025 @ 08:15:19.000" --plot eps.png
"""
import argparse
import csv
from collections import Counter
from datetime import datetime, timedelta

TS_FORMAT = "%b %d %Y @ %H:%M:%S.%f"  # ví dụ: Dec 13 2025 @ 06:46:45.792


def parse_ts(value: str) -> datetime:
    return datetime.strptime(value.strip(), TS_FORMAT)


def main() -> None:
    ap = argparse.ArgumentParser(description="Tính EPS từ báo cáo CSV của Wazuh")
    ap.add_argument("csv", help="tệp CSV có cột timestamp và agent.name")
    ap.add_argument("--agent", default="windows10victim", help="tên agent cần tính")
    ap.add_argument("--start", default="Dec 13 2025 @ 06:46:45.000", help="đầu khoảng (bao gồm)")
    ap.add_argument("--end", default="Dec 13 2025 @ 08:15:19.000", help="cuối khoảng (không bao gồm)")
    ap.add_argument("--plot", metavar="PNG", help="lưu biểu đồ số sự kiện theo từng giây")
    args = ap.parse_args()

    start, end = parse_ts(args.start), parse_ts(args.end)
    duration = (end - start).total_seconds()

    stamps = []
    with open(args.csv, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = [h.replace("\\", "") for h in next(reader)]  # Wazuh xuất "agent\.name"
        i_ts, i_agent = header.index("timestamp"), header.index("agent.name")
        for row in reader:
            if not row or row[i_agent] != args.agent:
                continue
            ts = parse_ts(row[i_ts])
            if start <= ts < end:
                stamps.append(ts)

    per_second = Counter(ts.replace(microsecond=0) for ts in stamps)
    eps = len(stamps) / duration
    peak_time, peak = per_second.most_common(1)[0] if per_second else (None, 0)

    print(f"Agent                  : {args.agent}")
    print(f"Khoảng thời gian       : {start} -> {end} ({duration:.0f} s)")
    print(f"Số sự kiện             : {len(stamps)}")
    print(f"EPS trung bình         : {eps:.4f} ~ {eps:.2f}")
    print(f"Số giây có sự kiện     : {len(per_second)}")
    if per_second:
        print(f"EPS cực đại            : {peak} (lúc {peak_time.time()})")
        print(f"TB trên giây có sự kiện: {len(stamps) / len(per_second):.2f}")

    if args.plot:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        n = int(duration)
        xs = [start + timedelta(seconds=k) for k in range(n)]
        ys = [per_second.get(x, 0) for x in xs]
        fig, ax = plt.subplots(figsize=(12, 4))
        ax.plot(xs, ys, linewidth=0.6)
        ax.axhline(eps, linestyle="--", linewidth=1, label=f"EPS trung bình = {eps:.2f}")
        ax.set_xlabel("Thời gian")
        ax.set_ylabel("Số sự kiện / giây")
        ax.set_title(f"EPS của agent {args.agent}")
        ax.legend()
        fig.tight_layout()
        fig.savefig(args.plot, dpi=120)
        print(f"Đã lưu biểu đồ         : {args.plot}")


if __name__ == "__main__":
    main()

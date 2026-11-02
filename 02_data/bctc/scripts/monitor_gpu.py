#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
monitor_gpu.py — Giám sát tài nguyên GPU theo thời gian thực cho hệ thống OCR BCTC.
Ghi log định kỳ và phát hiện cảnh báo quá tải VRAM / nhiệt độ cao.
"""

import os
import sys
import time
import subprocess
import json
import argparse
from datetime import datetime
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

LOG_FILE = Path(__file__).resolve().parent.parent / "gpu_monitor.log"


def get_gpu_status():
    """Truy vấn thông số GPU qua nvidia-smi."""
    cmd = [
        "nvidia-smi",
        "--query-gpu=name,memory.used,memory.total,utilization.gpu,temperature.gpu,power.draw",
        "--format=csv,noheader,nounits"
    ]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
        lines = res.stdout.strip().splitlines()
        gpus = []
        for line in lines:
            parts = [p.strip() for p in line.split(",")]
            if len(parts) >= 6:
                name, mem_used, mem_total, util, temp, power = parts[:6]
                gpus.append({
                    "name": name,
                    "mem_used_mib": float(mem_used),
                    "mem_total_mib": float(mem_total),
                    "mem_used_pct": round(float(mem_used) / float(mem_total) * 100, 1),
                    "util_pct": float(util),
                    "temp_c": float(temp),
                    "power_w": float(power),
                })
        return gpus
    except Exception as e:
        return [{"error": str(e)}]


def check_alerts(gpu_info):
    alerts = []
    if "error" in gpu_info:
        return [f"LỖI TRUY VẤN: {gpu_info['error']}"]

    if gpu_info["mem_used_pct"] >= 92.0:
        alerts.append(f"CẢNH BÁO VRAM: Đã dùng {gpu_info['mem_used_pct']}% ({gpu_info['mem_used_mib']:.0f}/{gpu_info['mem_total_mib']:.0f} MiB)")
    if gpu_info["temp_c"] >= 82.0:
        alerts.append(f"CẢNH BÁO NHIỆT ĐỘ: {gpu_info['temp_c']}°C (Khuyến nghị kiểm tra quạt làm mát)")
    return alerts


def log_status(gpu_info, alerts):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    alert_str = f" | ⚠️ ALERTS: {', '.join(alerts)}" if alerts else " | 🟢 OK"
    line = (
        f"[{now}] GPU: {gpu_info.get('name', 'N/A')} | "
        f"VRAM: {gpu_info.get('mem_used_mib', 0):.0f}/{gpu_info.get('mem_total_mib', 0):.0f} MiB ({gpu_info.get('mem_used_pct', 0)}%) | "
        f"Load: {gpu_info.get('util_pct', 0)}% | "
        f"Temp: {gpu_info.get('temp_c', 0)}°C | "
        f"Power: {gpu_info.get('power_w', 0):.1f}W"
        f"{alert_str}\n"
    )
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line)
    return line.strip()


def main():
    parser = argparse.ArgumentParser(description="GPU Health & Resource Monitor")
    parser.add_argument("--interval", type=int, default=15, help="Chu kỳ giám sát (giây, mặc định 15)")
    parser.add_argument("--once", action="store_true", help="Chỉ kiểm tra một lần rồi thoát")
    args = parser.parse_args()

    if args.once:
        gpus = get_gpu_status()
        for g in gpus:
            alerts = check_alerts(g)
            out = log_status(g, alerts)
            print(out)
            if alerts:
                for a in alerts:
                    print(f"  🚨 {a}")
        return

    print(f"[*] Bắt đầu Agent 3 - GPU Monitor (chu kỳ {args.interval}s). Ghi log vào: {LOG_FILE}")
    try:
        while True:
            gpus = get_gpu_status()
            for g in gpus:
                alerts = check_alerts(g)
                out = log_status(g, alerts)
                print(out, flush=True)
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\n[*] Đã dừng giám sát GPU.")


if __name__ == "__main__":
    main()

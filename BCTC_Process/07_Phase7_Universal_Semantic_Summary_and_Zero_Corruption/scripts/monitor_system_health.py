# -*- coding: utf-8 -*-
"""
scripts/monitor_system_health.py
Automated Hardware Guard: Checks GPU VRAM, CPU, and System RAM every 15 minutes (or custom interval).
Alerts immediately if memory thresholds are exceeded to prevent system crashes / OOM.
"""

import os
import sys
import time
import subprocess
import argparse
import psutil
from datetime import datetime

sys.stdout.reconfigure(encoding='utf-8')

VRAM_ALERT_THRESHOLD_MB = 15300  # Alert if Used VRAM > 15.3 GB (out of 16.3 GB)
RAM_ALERT_THRESHOLD_PCT = 90.0   # Alert if System RAM > 90% (out of 16.0 GB)

def get_gpu_metrics():
    """Queries NVIDIA GPU VRAM, Load, and Temperature via nvidia-smi."""
    try:
        cmd = [
            "nvidia-smi",
            "--query-gpu=memory.total,memory.used,memory.free,utilization.gpu,temperature.gpu",
            "--format=csv,noheader,nounits"
        ]
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
        line = res.stdout.strip()
        parts = [p.strip() for p in line.split(",")]
        return {
            "vram_total_mb": float(parts[0]),
            "vram_used_mb": float(parts[1]),
            "vram_free_mb": float(parts[2]),
            "gpu_load_pct": float(parts[3]),
            "gpu_temp_c": float(parts[4]),
            "status": "OK"
        }
    except Exception as e:
        return {"status": "ERROR", "error": str(e)}

def get_system_metrics():
    """Queries CPU and System RAM metrics via psutil."""
    vm = psutil.virtual_memory()
    cpu_pct = psutil.cpu_percent(interval=1.0)
    return {
        "ram_total_gb": round(vm.total / (1024**3), 2),
        "ram_used_gb": round(vm.used / (1024**3), 2),
        "ram_pct": vm.percent,
        "cpu_pct": cpu_pct
    }

def print_health_check(log_file=None):
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    gpu = get_gpu_metrics()
    sys_m = get_system_metrics()

    lines = []
    lines.append(f"[{now_str}] 🩺 SYSTEM HEALTH CHECK:")
    lines.append(f"  • CPU (i7-12700KF): {sys_m['cpu_pct']}% usage")
    lines.append(f"  • RAM Hệ thống (16GB): {sys_m['ram_used_gb']:.2f} / {sys_m['ram_total_gb']:.2f} GB ({sys_m['ram_pct']}%)")

    has_alert = False
    alert_messages = []

    if gpu.get("status") == "OK":
        v_total = gpu['vram_total_mb']
        v_used = gpu['vram_used_mb']
        v_pct = (v_used / v_total) * 100
        lines.append(f"  • GPU (RTX 5060 Ti): VRAM {v_used:,.0f} / {v_total:,.0f} MB ({v_pct:.1f}%) | Tải: {gpu['gpu_load_pct']}% | Nhiệt độ: {gpu['gpu_temp_c']}°C")

        if v_used >= VRAM_ALERT_THRESHOLD_MB:
            has_alert = True
            alert_messages.append(f"⚠️ CẢNH BÁO NGUY HIỂM: VRAM GPU đã đạt {v_used:,.0f} MB / {v_total:,.0f} MB (>93%)!")
    else:
        lines.append(f"  • GPU: Không thể đọc thông số ({gpu.get('error')})")

    if sys_m['ram_pct'] >= RAM_ALERT_THRESHOLD_PCT:
        has_alert = True
        alert_messages.append(f"⚠️ CẢNH BÁO NGUY HIỂM: RAM hệ thống đã đạt {sys_m['ram_pct']}% (>90%)!")

    if has_alert:
        lines.append("=" * 60)
        lines.extend(alert_messages)
        lines.append("Khuyến nghị: Tạm hoãn nạp batch mới, giải phóng bớt bộ nhớ KV cache!")
        lines.append("=" * 60)
    else:
        lines.append("  🟢 TRẠNG THÁI: TẤT CẢ CHỈ SỐ HOÀN TOÀN BÌNH THƯỜNG & AN TOÀN.")

    output_str = "\n".join(lines)
    print(output_str)

    if log_file:
        with open(log_file, "a", encoding="utf-8") as f:
            f.write(output_str + "\n\n")

    return not has_alert

def run_loop(interval_sec=900, log_file="system_health.log"):
    print("=" * 70)
    print(f"🚀 KHỞI ĐỘNG HỆ THỐNG GIÁM SÁT TÀI NGUYÊN (Mỗi {interval_sec // 60} phút / lần)")
    print(f"[*] Log lưu tại: {log_file}")
    print("=" * 70)
    while True:
        try:
            print_health_check(log_file=log_file)
            time.sleep(interval_sec)
        except KeyboardInterrupt:
            print("\n[!] Dừng hệ thống giám sát.")
            break
        except Exception as e:
            print(f"[!] Lỗi giám sát: {e}")
            time.sleep(30)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="System & GPU/CPU/RAM Monitor")
    parser.add_argument("--interval", type=int, default=900, help="Check interval in seconds (default: 900s = 15m)")
    parser.add_argument("--once", action="store_true", help="Run once and exit")
    parser.add_argument("--log-file", default="system_health.log", help="Log file path")
    args = parser.parse_args()

    if args.once:
        print_health_check(log_file=args.log_file)
    else:
        run_loop(interval_sec=args.interval, log_file=args.log_file)

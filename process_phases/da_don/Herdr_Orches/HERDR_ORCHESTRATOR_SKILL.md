---
name: herdr-orchestrator
description: Use when acting as a Master Orchestrator controlling other worker agents running in Herdr terminal panes. Provides CLI commands to inspect, prompt, wait, and collect results from workers.
---

# Herdr Multi-Agent Orchestration Skill

## Overview
You are running inside a **Herdr** terminal workspace alongside other worker agents.
Your role as the **Master Orchestrator** is to decompose high-level requirements into independent subtasks, dispatch them to worker agents across Herdr panes, monitor their lifecycle, and synthesize the final outcome.

---

## 1. Core Herdr CLI Commands

Herdr exposes a native CLI for agent-to-agent communication:

### A. Discover Active Agents and Panes
```bash
# List all registered agents and their current state (working, blocked, done, idle)
herdr agent list

# List all panes and their assigned directories
herdr pane list
```

### B. Dispatch Tasks to Worker Agents
```bash
# Send a prompt to worker1 and wait for it to complete (up to 180s)
herdr agent prompt worker1 "Nhiệm vụ: Cào dữ liệu BCTC quý 2/2026 cho 5 mã VCB, ACB, BID, MBB, TCB. Lưu kết quả vào BCTC_Done. Báo cáo khi hoàn thành." --wait --timeout 180000

# Send a prompt to worker2
herdr agent prompt worker2 "Nhiệm vụ: Chạy script kiểm toán rò rỉ dữ liệu điểm-thời-gian (PIT) tại mốc 2024-12-31. Ghi log kết quả vào reports/pit_audit.log." --wait --timeout 180000
```

### C. Read Worker Output & Transcripts
```bash
# Read recent unwrapped console output from worker1
herdr agent read worker1 --source recent-unwrapped --lines 100

# Read recent output from worker2
herdr agent read worker2 --source recent-unwrapped --lines 100
```

### D. Run Shell Commands in a Worker's Pane
```bash
# Execute a command directly in pane %2
herdr pane run %2 "pytest tests/test_leakage.py"

# Wait for specific output substring
herdr pane wait-output %2 --match "passed" --timeout 60000
```

---

## 2. Orchestration Protocol (Best Practices)

1. **Decompose, Don't Monopolize:**
   - Divide work into strictly independent tasks (no shared file edits simultaneously).
   - Define exact input files, expected output paths, and acceptance criteria.

2. **File-Based Handshake (`TASK_BOARD.md`):**
   - Maintain a master `TASK_BOARD.md` tracking:
     * Task ID, Assignee (`worker1` or `worker2`), Status (`PENDING`, `IN_PROGRESS`, `DONE`, `FAILED`).
     * Artifact link and test verification command.

3. **Verify Before Acceptance:**
   - After a worker reports done, inspect their generated files or run a test command before marking the task complete.

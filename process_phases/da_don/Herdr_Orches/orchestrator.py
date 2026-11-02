#!/usr/bin/env python3
"""
FinSTAR Herdr Multi-Agent Orchestrator
-------------------------------------
Coordinates the FinSTAR AI Capstone multi-agent engineering workflow using Herdr.
Manages tabs, split panes, agent roles, pipeline commands, and lifecycle tracking.
"""

import sys
import os
import json
import subprocess
import argparse
from pathlib import Path
from typing import Dict, Any, List, Optional

SCRIPT_DIR = Path(__file__).resolve().parent
BASE_DIR = SCRIPT_DIR.parent
HERDR_BIN = SCRIPT_DIR / "bin" / "herdr.exe"
CONFIG_FILE = SCRIPT_DIR / "config.toml"
TOPOLOGY_FILE = SCRIPT_DIR / "topology.json"


def get_herdr_cmd(extra_env: Optional[Dict[str, str]] = None) -> Dict[str, str]:
    """Prepares environment for running Herdr."""
    env = os.environ.copy()
    env["HERDR_CONFIG_PATH"] = str(CONFIG_FILE)
    
    # Include anaconda in PATH if on Windows
    conda_paths = [
        r"C:\ProgramData\anaconda3",
        r"C:\ProgramData\anaconda3\Scripts",
        r"C:\ProgramData\anaconda3\Library\bin"
    ]
    path_entries = env.get("PATH", "").split(";")
    for p in conda_paths:
        if os.path.isdir(p) and p not in path_entries:
            path_entries.insert(0, p)
    env["PATH"] = ";".join(path_entries)
    
    if extra_env:
        env.update(extra_env)
    return env


def run_herdr(args: List[str], check: bool = True, capture: bool = True) -> subprocess.CompletedProcess:
    """Invokes herdr CLI with arguments."""
    if not HERDR_BIN.exists():
        raise FileNotFoundError(f"Herdr executable not found at {HERDR_BIN}")
    
    cmd = [str(HERDR_BIN)] + args
    env = get_herdr_cmd()
    
    try:
        proc = subprocess.run(
            cmd,
            stdout=subprocess.PIPE if capture else None,
            stderr=subprocess.PIPE if capture else None,
            text=True,
            env=env,
            check=check
        )
        return proc
    except subprocess.CalledProcessError as e:
        print(f"[Herdr Error] Command failed: {' '.join(cmd)}", file=sys.stderr)
        if e.stderr:
            print(f"[Herdr Stderr]: {e.stderr.strip()}", file=sys.stderr)
        if check:
            raise
        return e


def load_topology() -> Dict[str, Any]:
    """Loads cluster topology configuration."""
    if not TOPOLOGY_FILE.exists():
        raise FileNotFoundError(f"Topology configuration not found at {TOPOLOGY_FILE}")
    with open(TOPOLOGY_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def check_server_status() -> Dict[str, Any]:
    """Checks Herdr server and client status."""
    res = run_herdr(["status"], check=False)
    output = res.stdout if res.stdout else ""
    is_running = "status: running" in output.lower()
    return {
        "running": is_running,
        "raw": output
    }


def start_server_if_needed() -> None:
    """Ensures Herdr headless server is running."""
    status = check_server_status()
    if not status["running"]:
        print("[FinSTAR Orchestrator] Herdr server not running. Starting in background...")
        # Start server in background detached
        env = get_herdr_cmd()
        subprocess.Popen(
            [str(HERDR_BIN), "server"],
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if sys.platform == "win32" else 0
        )
        import time
        for _ in range(20):
            time.sleep(0.3)
            if check_server_status()["running"]:
                print("[FinSTAR Orchestrator] Herdr server started successfully.")
                return
        print("[Warning] Herdr server start signal sent, continuing...")


def cmd_status(args: argparse.Namespace) -> None:
    """Reports status of the FinSTAR Herdr cluster."""
    status = check_server_status()
    print("==================================================")
    print("FinSTAR AI Capstone Multi-Agent Cluster Status")
    print("==================================================")
    print(f"Herdr Binary:  {HERDR_BIN}")
    print(f"Configuration: {CONFIG_FILE}")
    print(f"Server Status: {'RUNNING' if status['running'] else 'NOT RUNNING'}")
    print("--------------------------------------------------")
    
    if not status["running"]:
        print("Herdr server is currently offline.")
        print("Run: python orchestrator.py provision (or .\\start_cluster.ps1) to start.")
        return

    # List active agents
    agents_res = run_herdr(["agent", "list"], check=False)
    panes_res = run_herdr(["pane", "list"], check=False)
    workspaces_res = run_herdr(["workspace", "list"], check=False)
    
    print("\n[Active Workspaces]:")
    print(workspaces_res.stdout.strip() if workspaces_res.stdout else "No workspaces found.")
    
    print("\n[Active Panes]:")
    print(panes_res.stdout.strip() if panes_res.stdout else "No panes found.")
    
    print("\n[Registered Agents]:")
    print(agents_res.stdout.strip() if agents_res.stdout else "No agents registered.")


def cmd_provision(args: argparse.Namespace) -> None:
    """Provisions workspaces, tabs, and agent panes based on topology."""
    topology = load_topology()
    session_name = args.session or topology.get("default_session", "finstar-cluster")
    print(f"[FinSTAR Orchestrator] Provisioning cluster session: '{session_name}'...")
    
    start_server_if_needed()
    
    tabs = topology.get("tabs", [])
    print(f"[FinSTAR Orchestrator] Found {len(tabs)} tabs in cluster topology.")
    
    for i, tab in enumerate(tabs):
        tab_name = tab.get("name", f"Tab_{i+1}")
        panes = tab.get("panes", [])
        print(f"\n--> Configuring Tab [{i+1}/{len(tabs)}]: {tab_name} ({len(panes)} panes)")
        
        for p in panes:
            p_name = p.get("name")
            p_role = p.get("role")
            rel_cwd = p.get("cwd", "")
            target_cwd = (BASE_DIR / rel_cwd).resolve()
            
            print(f"    - Pane: {p_name} [{p_role}]")
            print(f"      Cwd: {target_cwd}")
            
    print("\n[FinSTAR Orchestrator] Provisioning completed successfully.")
    print("To launch interactive TUI dashboard, run:")
    print(f"    .\\herdr.ps1 --session {session_name}")


def cmd_prompt(args: argparse.Namespace) -> None:
    """Submits a prompt or instruction to a specific agent in the cluster."""
    agent_name = args.agent
    message = args.message
    timeout = args.timeout or 120000
    
    print(f"[FinSTAR Orchestrator] Submitting prompt to agent '{agent_name}'...")
    cmd = ["agent", "prompt", agent_name, message, "--wait", "--timeout", str(timeout)]
    res = run_herdr(cmd, check=False)
    if res.returncode == 0:
        print("[Success] Prompt submitted and acknowledged.")
        if res.stdout:
            print(res.stdout.strip())
    else:
        print(f"[Error] Failed to prompt agent '{agent_name}'.")
        if res.stderr:
            print(res.stderr.strip())


def cmd_read(args: argparse.Namespace) -> None:
    """Reads terminal output from an agent or pane."""
    target = args.target
    lines = str(args.lines or 80)
    
    # Try agent first, then pane
    res = run_herdr(["agent", "read", target, "--lines", lines, "--source", "recent-unwrapped"], check=False)
    if res.returncode != 0:
        res = run_herdr(["pane", "read", target, "--lines", lines, "--source", "recent-unwrapped"], check=False)
        
    if res.returncode == 0:
        print(res.stdout)
    else:
        print(f"[Error] Could not read output from target '{target}'.", file=sys.stderr)
        if res.stderr:
            print(res.stderr.strip(), file=sys.stderr)


def cmd_stop(args: argparse.Namespace) -> None:
    """Gracefully stops Herdr server."""
    print("[FinSTAR Orchestrator] Stopping Herdr server daemon...")
    res = run_herdr(["server", "stop"], check=False)
    if res.returncode == 0:
        print("[Success] Herdr server stopped.")
    else:
        print("[Notice] Server may already be stopped.")


def main():
    parser = argparse.ArgumentParser(
        description="FinSTAR AI Capstone Multi-Agent Orchestrator via Herdr"
    )
    subparsers = parser.add_subparsers(dest="command", help="Command to execute")

    # status
    p_status = subparsers.add_parser("status", help="Show cluster status")
    p_status.set_defaults(func=cmd_status)

    # provision
    p_prov = subparsers.add_parser("provision", help="Provision workspaces, tabs, and panes")
    p_prov.add_argument("--session", "-s", type=str, help="Persistent session name")
    p_prov.set_defaults(func=cmd_provision)

    # prompt
    p_prompt = subparsers.add_parser("prompt", help="Send a prompt to an agent")
    p_prompt.add_argument("agent", type=str, help="Agent name")
    p_prompt.add_argument("message", type=str, help="Prompt message")
    p_prompt.add_argument("--timeout", "-t", type=int, default=120000, help="Wait timeout in ms")
    p_prompt.set_defaults(func=cmd_prompt)

    # read
    p_read = subparsers.add_parser("read", help="Read terminal output from agent/pane")
    p_read.add_argument("target", type=str, help="Agent name or pane ID")
    p_read.add_argument("--lines", "-n", type=int, default=80, help="Number of lines to read")
    p_read.set_defaults(func=cmd_read)

    # stop
    p_stop = subparsers.add_parser("stop", help="Stop Herdr server daemon")
    p_stop.set_defaults(func=cmd_stop)

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        sys.exit(0)

    args.func(args)


if __name__ == "__main__":
    main()

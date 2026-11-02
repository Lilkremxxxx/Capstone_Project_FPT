#!/usr/bin/env python3
"""Push training runs from a GPU machine to FinSTAR Console. Standard library only (no install needed).

CLI:
    export FINSTAR_SERVER=http://100.82.138.69:8945 FINSTAR_TOKEN=fst_...
    python finstar_push.py heartbeat --machine PC1 --gpu "RTX 4090" --vram 24
    RUN=$(python finstar_push.py start --experiment T1+ --name t1_qwen_lora --machine PC1 --config config.json)
    python finstar_push.py event $RUN --epoch 1 --metric loss=0.91 --metric val_mcc=0.12
    python finstar_push.py artifact $RUN preds_t1.parquet
    python finstar_push.py finish $RUN --status done --train-seconds 5400

Python:
    from finstar_push import FinstarRun
    run = FinstarRun(server, token, experiment="T1+", name="t1_qwen_lora", machine="PC1", config=cfg)
    run.event(epoch=1, loss=0.9, val_mcc=0.1); run.artifact("preds_t1.parquet"); run.finish(train_seconds=5400)
"""

from __future__ import annotations

import argparse
import json
import mimetypes
import os
import sys
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path
from typing import Any


class FinstarClient:
    def __init__(self, server: str | None = None, token: str | None = None, timeout: float = 60):
        self.server = (server or os.environ.get("FINSTAR_SERVER", "")).rstrip("/")
        self.token = token or os.environ.get("FINSTAR_TOKEN", "")
        self.timeout = timeout
        if not self.server or not self.token:
            raise SystemExit("FINSTAR_SERVER and FINSTAR_TOKEN are required (env or arguments)")

    def _request(
        self, method: str, path: str, body: bytes | None = None, content_type: str = "application/json"
    ) -> Any:
        req = urllib.request.Request(f"{self.server}/api/v1/mlops{path}", data=body, method=method)
        req.add_header("Authorization", f"Bearer {self.token}")
        if body is not None:
            req.add_header("Content-Type", content_type)
        for attempt in range(3):
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as r:
                    raw = r.read()
                    return json.loads(raw) if raw else None
            except urllib.error.HTTPError as e:
                detail = e.read().decode(errors="replace")[:500]
                if e.code < 500:
                    raise RuntimeError(f"{method} {path} -> {e.code}: {detail}") from None
                err = f"{e.code}: {detail}"
            except urllib.error.URLError as e:
                err = str(e.reason)
            time.sleep(2**attempt)
        raise RuntimeError(f"{method} {path} failed after retries: {err}")

    def post(self, path: str, payload: dict[str, Any]) -> Any:
        return self._request("POST", path, json.dumps(payload).encode())

    def upload(self, path: str, file: str | Path, kind: str = "preds") -> Any:
        p = Path(file)
        boundary = uuid.uuid4().hex
        ctype = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
        head = (
            f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{p.name}"\r\n'
            f"Content-Type: {ctype}\r\n\r\n"
        ).encode()
        body = head + p.read_bytes() + f"\r\n--{boundary}--\r\n".encode()
        return self._request("POST", f"{path}?kind={kind}", body, f"multipart/form-data; boundary={boundary}")

    def heartbeat(
        self, machine: str, gpu: str | None = None, vram_gb: float | None = None, status: str = "idle", **info: Any
    ) -> Any:
        return self.post(
            "/machines/heartbeat", {"name": machine, "gpu": gpu, "vram_gb": vram_gb, "status": status, "info": info}
        )


class FinstarRun:
    """One training run. Create it at the start of training; every method is one HTTP call."""

    def __init__(
        self,
        server: str | None,
        token: str | None,
        *,
        experiment: str,
        name: str,
        machine: str | None = None,
        config: dict[str, Any] | None = None,
        params_count: int | None = None,
        vram_gb: float | None = None,
        run_id: str | None = None,
    ):
        self.client = FinstarClient(server, token)
        self.id = (
            run_id
            or self.client.post(
                "/runs",
                {
                    "experiment": experiment,
                    "name": name,
                    "machine": machine,
                    "config": config or {},
                    "params_count": params_count,
                    "vram_gb": vram_gb,
                },
            )["id"]
        )

    def event(
        self, epoch: int | None = None, step: int | None = None, message: str | None = None, **metrics: float
    ) -> Any:
        return self.client.post(
            f"/runs/{self.id}/events", {"epoch": epoch, "step": step, "metrics": metrics, "message": message}
        )

    def artifact(self, file: str | Path, kind: str = "preds") -> Any:
        return self.client.upload(f"/runs/{self.id}/artifacts", file, kind)

    def finish(
        self,
        status: str = "done",
        train_seconds: float | None = None,
        vram_gb: float | None = None,
        params_count: int | None = None,
    ) -> Any:
        return self.client.post(
            f"/runs/{self.id}/finish",
            {"status": status, "train_seconds": train_seconds, "vram_gb": vram_gb, "params_count": params_count},
        )


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--server", default=None)
    ap.add_argument("--token", default=None)
    sub = ap.add_subparsers(dest="cmd", required=True)
    h = sub.add_parser("heartbeat")
    h.add_argument("--machine", required=True)
    h.add_argument("--gpu")
    h.add_argument("--vram", type=float)
    h.add_argument("--status", default="idle")
    s = sub.add_parser("start")
    s.add_argument("--experiment", required=True)
    s.add_argument("--name", required=True)
    s.add_argument("--machine")
    s.add_argument("--config", help="JSON file")
    s.add_argument("--params", type=int)
    s.add_argument("--vram", type=float)
    e = sub.add_parser("event")
    e.add_argument("run")
    e.add_argument("--epoch", type=int)
    e.add_argument("--step", type=int)
    e.add_argument("--message")
    e.add_argument("--metric", action="append", default=[], help="name=value")
    a = sub.add_parser("artifact")
    a.add_argument("run")
    a.add_argument("file")
    a.add_argument("--kind", default="preds")
    f = sub.add_parser("finish")
    f.add_argument("run")
    f.add_argument("--status", default="done")
    f.add_argument("--train-seconds", type=float)
    f.add_argument("--vram", type=float)
    args = ap.parse_args(argv)
    c = FinstarClient(args.server, args.token)
    if args.cmd == "heartbeat":
        out = c.heartbeat(args.machine, args.gpu, args.vram, args.status)
    elif args.cmd == "start":
        cfg = json.loads(Path(args.config).read_text()) if args.config else {}
        out = FinstarRun(
            args.server,
            args.token,
            experiment=args.experiment,
            name=args.name,
            machine=args.machine,
            config=cfg,
            params_count=args.params,
            vram_gb=args.vram,
        ).id
        print(out)
        return
    elif args.cmd == "event":
        metrics = {k: float(v) for k, v in (m.split("=", 1) for m in args.metric)}
        out = FinstarRun(args.server, args.token, experiment="", name="", run_id=args.run).event(
            args.epoch, args.step, args.message, **metrics
        )
    elif args.cmd == "artifact":
        out = FinstarRun(args.server, args.token, experiment="", name="", run_id=args.run).artifact(
            args.file, args.kind
        )
    else:
        out = FinstarRun(args.server, args.token, experiment="", name="", run_id=args.run).finish(
            args.status, args.train_seconds, args.vram
        )
    print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as exc:
        print(exc, file=sys.stderr)
        sys.exit(1)

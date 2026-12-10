"""MLOps ingest worker: scores queued `preds_*.parquet` artifacts (own process; pyarrow/sklearn never load in the API).

python -m app.workers.mlops          # poll every 10 s
python -m app.workers.mlops --once   # process what is queued, then exit
"""

from __future__ import annotations

import argparse
import asyncio
import logging
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import pyarrow.parquet as pq
from sqlalchemy import delete, select, text, update
from sqlalchemy.dialects.postgresql import insert

from app.db.fincap import fincap_engine
from app.db.session import SessionLocal
from app.modules.mlops.metrics import REQUIRED, block_bootstrap, confusion, pred_labels, score
from app.modules.mlops.models import Prediction, RunArtifact, RunMetric

log = logging.getLogger("mlops")
MAX_ROWS = 2_000_000
MAX_RG_BYTES = 256 * 1024 * 1024  # a row group is decoded whole into memory
GT_SQL = text(
    "SELECT sample_id, ticker, date, split, label_direction, excess_return_5d "
    "FROM finstar_gt.ground_truth_final WHERE sample_id = ANY(:ids)"
)


async def ground_truth(sample_ids: list[str]) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    async with fincap_engine.connect() as conn:
        for i in range(0, len(sample_ids), 5000):
            rows = (await conn.execute(GT_SQL, {"ids": sample_ids[i : i + 5000]})).mappings()
            out.update({r["sample_id"]: dict(r) for r in rows})
    return out


async def process(art: RunArtifact) -> dict[str, Any]:
    pf = pq.ParquetFile(art.path)
    if pf.metadata.num_rows > MAX_ROWS or any(
        pf.metadata.row_group(i).total_byte_size > MAX_RG_BYTES for i in range(pf.num_row_groups)
    ):
        raise ValueError("file parquet quá lớn")
    missing = [c for c in REQUIRED if c not in pf.schema_arrow.names]
    if missing:
        raise ValueError(f"thiếu cột {missing}; cần {list(REQUIRED)}")
    joined: list[dict[str, Any]] = []
    for rg in range(pf.num_row_groups):  # row group at a time: the file never sits in memory whole
        tbl = pf.read_row_group(rg, columns=list(REQUIRED)).to_pylist()
        gt = await ground_truth([r["sample_id"] for r in tbl])
        for r in tbl:
            g = gt.get(r["sample_id"])
            if g is None:
                continue
            joined.append(r | g)
    if not joined:
        raise ValueError("không có sample_id nào khớp ground_truth_final")
    labels = pred_labels([r["p_flat"] for r in joined], [r["p_down"] for r in joined], [r["p_up"] for r in joined])
    for r, lab in zip(joined, labels, strict=True):
        r["pred_label"] = int(lab)
    async with SessionLocal() as s, s.begin():
        await s.execute(delete(Prediction).where(Prediction.run_id == art.run_id))
        for i in range(0, len(joined), 2000):
            await s.execute(
                insert(Prediction).values(
                    [
                        {
                            "run_id": art.run_id,
                            "sample_id": r["sample_id"],
                            "ticker": r["ticker"],
                            "date": r["date"],
                            "split": r["split"],
                            "label_direction": r["label_direction"],
                            "excess_return_5d": r["excess_return_5d"],
                            "p_flat": float(r["p_flat"]),
                            "p_down": float(r["p_down"]),
                            "p_up": float(r["p_up"]),
                            "pred_excess": None if r["pred_excess"] is None else float(r["pred_excess"]),
                            "pred_label": r["pred_label"],
                            "explanation": r["explanation"],
                        }
                        for r in joined[i : i + 2000]
                    ]
                )
            )
        await s.execute(delete(RunMetric).where(RunMetric.run_id == art.run_id))
        summary = {}
        for split in sorted({r["split"] for r in joined}):
            rows = [r for r in joined if r["split"] == split and r["label_direction"] is not None]
            if len(rows) < 10:
                continue
            y, yp = [r["label_direction"] for r in rows], [r["pred_label"] for r in rows]
            pe = [np.nan if r["pred_excess"] is None else r["pred_excess"] for r in rows]
            ex = [np.nan if r["excess_return_5d"] is None else r["excess_return_5d"] for r in rows]
            sc = score(y, yp, pe, ex)
            ci = block_bootstrap([r["date"] for r in rows], y, yp, pe, ex)
            s.add(
                RunMetric(
                    run_id=art.run_id,
                    artifact_id=art.id,
                    split=split,
                    n=len(rows),
                    ci=ci,
                    confusion=confusion(y, yp),
                    computed_at=datetime.now(UTC),
                    **sc,
                )
            )
            summary[split] = sc | {"n": len(rows)}
    return {"rows": len(joined), "metrics": summary}


async def process_one() -> bool:
    async with SessionLocal() as s:
        art = await s.scalar(
            select(RunArtifact)
            .where(RunArtifact.status == "queued", RunArtifact.kind == "preds")
            .order_by(RunArtifact.created_at)
            .limit(1)
        )
        if art is None:
            return False
        art.status = "processing"
        await s.commit()
        try:
            result = await process(art)
            art.status, art.rows, art.error = "done", result["rows"], None
            Path(art.path).unlink(missing_ok=True)  # predictions live in the DB; failed files stay for debugging
            log.info("artifact %s: %s", art.filename, result["metrics"])
        except Exception as exc:
            art.status, art.error = "failed", str(exc)[:1000]
            log.warning("artifact %s failed: %s", art.filename, exc)
        await s.commit()
    return True


async def loop(once: bool) -> None:
    async with SessionLocal() as s:  # a crash mid-run left these stuck; nothing else is processing at startup
        await s.execute(update(RunArtifact).where(RunArtifact.status == "processing").values(status="queued"))
        await s.commit()
    while True:
        while await process_one():
            pass
        if once:
            return
        await asyncio.sleep(10)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    ap = argparse.ArgumentParser()
    ap.add_argument("--once", action="store_true")
    asyncio.run(loop(ap.parse_args().once))


if __name__ == "__main__":
    main()

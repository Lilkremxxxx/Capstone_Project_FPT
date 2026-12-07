"""Load the built graph and take point-in-time snapshots."""
import pandas as pd

from common import OUT


def load():
    return pd.read_parquet(OUT / "nodes.parquet"), pd.read_parquet(OUT / "edges.parquet")


def snapshot(date, edges=None, include_snapshot_only=False):
    """Edges known on `date`: pit_safe and valid_from <= date < valid_to (valid_to null = still current).

    include_snapshot_only=True also returns the pit_safe=False edges (today's Vietcap/Wikidata profile, filings with
    no publication date). Those are for display only: they are NOT knowable at `date`.
    """
    e = load()[1] if edges is None else edges
    d = pd.Timestamp(date)
    live = e.pit_safe & (e.valid_from <= d) & (e.valid_to.isna() | (d < e.valid_to))
    if include_snapshot_only:
        live |= ~e.pit_safe
    return e[live]

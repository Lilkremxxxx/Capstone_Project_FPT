"""The DB explorer must never serve system catalogs (pg_stats samples password hashes) or owner-only tables.
The 404 guards answer before any database connection is made, so these tests do not depend on table sizes."""

import pytest

from app.modules.data.explorer import owner_only
from tests.integration.conftest import _client, people  # noqa: F401

DATA = "/api/v1/data/databases"


@pytest.mark.parametrize("who", ["owner", "co"])
@pytest.mark.parametrize(
    "path",
    [
        "finstar_app/tables/pg_catalog/pg_stats",
        "finstar_app/tables/information_schema/tables",
        "finstar_app/tables/pg_toast/pg_toast_1",
        "fin_cap/tables/pg_catalog/pg_stats",
    ],
)
async def test_system_catalogs_are_closed_to_everyone(people, who, path) -> None:  # noqa: F811
    client = await _client(people[who])
    assert (await client.get(f"{DATA}/{path}")).status_code == 404
    await client.aclose()


@pytest.mark.parametrize(
    "path",
    [
        "finstar_app/tables/mlops/predictions",
        "finstar_app/tables/mlops/run_metrics",
        "finstar_app/tables/app/users",
        "fin_cap/tables/bctc/train_ready_v5",
        "fin_cap/tables/finstar/labels",
        "fin_cap/tables/finstar_gt/ground_truth_final",
    ],
)
async def test_owner_only_tables_are_hidden_from_co_admins(people, path) -> None:  # noqa: F811
    co = await _client(people["co"])
    assert (await co.get(f"{DATA}/{path}")).status_code == 404
    await co.aclose()


def test_owner_only_rule() -> None:
    assert owner_only("fin_cap", "bctc", "train_ready_v5") and owner_only("fin_cap", "finstar", "labels")
    assert not owner_only("fin_cap", "bctc", "annual_summary")


async def test_listing_hides_owner_only_tables_from_co_admins(people) -> None:  # noqa: F811
    co = await _client(people["co"])
    listed = {(t["schema"], t["name"]) for t in (await co.get(f"{DATA}/finstar_app/tables")).json()}
    await co.aclose()
    assert not {s for s, _ in listed} & {"app", "pg_catalog", "information_schema"}
    assert not listed & {("mlops", "predictions"), ("mlops", "run_metrics")}

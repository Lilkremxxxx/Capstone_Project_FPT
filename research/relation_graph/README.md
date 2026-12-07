# Relation graph between the 48 stocks (research, not used by the final model)

Thesis: Chapter 3, paragraph "Relation graph" (Figure "Links of VIC") and Chapter 5, the paragraph on relations between stocks.
Built 01–04/12/2026, after the submission code was frozen. **The released models (`model/weights/`) do not use it.** Both pre-registered tests below failed, so the graph is kept for explanation and the web demo only.

The working notes inside the subfolders are in Vietnamese.

## Layout

| Folder | What it holds |
|---|---|
| `graph_build/` | Graph built by code from financial-statement notes (subsidiaries, associates, investments, related parties), plus market, news and snapshot sources. `code/build_graph.py` runs all sources; `code/graph.py` gives the point-in-time snapshot; `code/selfcheck.py` (7 checks) and `code/handcheck.py` (20 hand-checked edges, 17 correct). Output in `out/` (9,507 edges, 2,151 nodes). Method: `METHOD.md` |
| `merged/` | Merge with the LLM-extracted graph (`KG_copy/`, copy of the teammate's code; a few one-line expressions were later written out in full for readability, see `SUBMISSION_AUDIT.md` §12). `code/clean_bctc.py` (drops 62 OCR junk names), `code/map_to_nam.py` (schema), `code/agree_own.py` (agreement 91/105), `code/merge_freeze.py` (frozen graph), `code/pair_paths.py` (48 × 48 path table), `code/draw_vic_static.py` (thesis figure). Summary: `README.md` |
| `merged/KG_copy/data/frozen_merged_2026-12-02/` | The frozen merged graph: `edge_events.parquet`, 18,328 dated link records, sha256 in `SHA256.txt` (`fb52ff51…`) |
| `merged/PREREG_RETRAIN.md`, `merged/RETRAIN_RESULT.md`, `merged/results_retrain/` | Test 1: graph-neighbour columns in multi-horizon LightGBM on 48 stocks |
| `gnn_131/` | Test 2: graph-attention network on 131 HOSE stocks (`code/ext_graph.py`, `code/run_gnn_ext.py`), rules and results in `NHAT_KY_49_luat_va_ket_qua.md`, raw logs in `ket_qua/` |
| `RESEARCH_ENTITY_GRAPH.md` | Literature and design notes written before building |

## Rules used by every graph

- A link counts only from the publication date of its document (`valid_from`), never from the event date.
- A link lapses after 24 months without new evidence.
- On 02/12/2026 the merged graph connects 117 of the 1,128 stock pairs (116 directly, 1 through a two-step path: MBB–VNM via SCIC).

## Results (development folds F2023, F2024, Fval; test never read)

| Test | Rule fixed in advance | Result |
|---|---|---|
| 1. LightGBM + graph-neighbour columns (MHK_merged) | mean AUC − MHc ≥ +0.005, ≥ 2/3 folds positive, above shuffled / same-sector / correlation graphs | **Failed**: 0.5570 vs MHc 0.5602 (−0.003), 0/3 folds |
| 1b. News linked through subsidiary names (MHL_alias) | same | **Failed**: 0.5564 (−0.004), 0/3 folds |
| 2. GNN[G] vs GNN[none], 131 stocks, price inputs only | same | **Failed**: −0.009 mean, 0/3 folds; no better than randomly rewired links |

These folds were used for many earlier decisions, so the confidence intervals are descriptive only.

## What is not included

Following [`DATA_ACCESS.md`](../../DATA_ACCESS.md), raw inputs are left out: OCR text of the statements (`graph_build/raw/`), LLM request/response files with quoted annual-report and news text, and news titles with Gemini tone scores. Scripts that need them (and a few hard-coded paths of the original PC) will not run from this folder alone; the frozen outputs above are what the thesis reports.

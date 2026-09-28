# Three-PC BCTC Ticker Allocation Design

## Goal

Partition the existing 48-ticker universe into three non-overlapping groups of 16, make each prompt and universe JSON describe the same ownership, and place each ticker folder under its machine-specific data root without interrupting active extraction.

## Approved allocation

| Machine folder | Assigned tickers (16 each) |
|---|---|
| `PC_Bang` | `CII DXG FPT HAG HPG ITA KBC MWG NVL SBT VHM VIC VNM DGC DCM DPM` |
| `PC_Tuan` | `VRE KDH PDR SSI VND VCI NKG HSG MSN SAB GAS PLX POW PVD GMD HAH` |
| `Lap_Nam` | `ACB BID CTG HDB LPB MBB SHB STB TCB VCB VIB VPB BVH FRT PNJ VJC` |

The three active/recently active assignments `CII`, `KDH`, `PDR`, and `VRE` remain with the currently designated owners in this allocation: CII stays with Bằng; VRE/KDH/PDR stay with Tuấn. No ticker may appear in more than one machine's assignment.

## Data layout and pipeline interface

Each ticker directory will be located at:

```text
BCTC_Theo_Ma/<MACHINE_FOLDER>/<TICKER>/
```

Its existing raw PDFs, extraction outputs, and evaluations move together unchanged. `scripts/run_ticker_batch.py` will accept `--data-root`; its default remains the existing `BCTC_Theo_Ma` root for backwards compatibility. Per-machine prompts will pass the corresponding machine folder as `--data-root`. The evaluator already accepts `--data-root` and will be invoked with the same root.

## Files in scope

- `Prompt.md`: PC_Bang assignment and root path.
- `prompt_1.md`: PC_Tuan assignment and root path.
- `prompt_2.md`: Lap_Nam assignment and root path.
- `universe_part1.json`: exactly the PC_Tuan 16-symbol set, with valid counts/categories.
- `universe_part2.json`: exactly the Lap_Nam 16-symbol set, with valid counts/categories.
- `scripts/run_ticker_batch.py` and its tests: configurable data root with backwards-compatible default.
- `Task.md`: update only the machine-allocation section to avoid contradictory ownership instructions.
- `BCTC_Theo_Ma/`: create the three machine folders and move all 48 ticker directories to their assigned owner.

`Prompt.md` is ignored by the repository's `*.md` ignore rule, so it must be explicitly force-added to the requested commit. Other ignored or untracked user data (including `GPT_output/`) must remain untouched and excluded.

## Active-job safety

Do not interrupt the active CII extraction or relocate any ticker in the legacy runner's in-memory 16-ticker queue until that batch process exits. Tickers outside that legacy queue are safe to move after the new path-aware configuration is verified. Do not assume the remote Tuấn PDR job has finished based on this computer's process list; keep PDR at the old root until that job is confirmed complete. Preserve all active-job outputs and caches.

## Validation

- Verify each prompt and JSON contains exactly its assigned symbols.
- Verify the three assignments union to the 48 existing ticker directories with no overlap or omissions.
- Test `--data-root` path selection and the unchanged default behavior.
- Run the focused batch-runner tests and full project tests.
- After migration, verify every ticker folder exists exactly once under its owner and sample PDFs/outputs remain readable.
- Check Git diff, ensure ignored `GPT_output/` is excluded, then commit on the current `crawl_bctc` branch; do not push.

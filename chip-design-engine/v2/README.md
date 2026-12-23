# SAVRAN engine v2 — autonomous architecture search (first block: ML-KEM forward NTT)

Decision record: `docs/decisions/ADR-012-engine-v2-market-race.md`. No language model runs inside the loop.

| file | role |
|---|---|
| `workloads/ntt_mlkem/golden.py` | FIPS 203 NTT/NTT^-1/MultiplyNTTs golden model (checked against schoolbook negacyclic multiplication) |
| `workloads/ntt_mlkem/market.json` | published competitor numbers with sources |
| `gf2.py`, `arch_ntt.py` | genome, exact static analysis (bank conflicts, row consistency, hazards, cycles), constructive schedules |
| `reduction.py`, `reducer_lib.py` | reduction-circuit IR, exhaustive proof, engine-invented recipes, library with unit costs |
| `gen_ntt.py` | genome -> synthesizable Verilog + testbench |
| `verify.py` | Icarus simulation vs the golden model (+ exact cycle check) |
| `cost.py` | SYNTH:sky130 (logic kGE, delay) and SYNTH:xc7-yosys (LUT/FF/DSP) |
| `operators.py`, `engine.py` | structural operators, UCB1 operator learning, surrogate filter, Pareto archive, resumable loop |
| `market.py`, `report.py` | market comparison and `memory/REPORT.md` |
| `memory/` | design memory (`designs/run-*.jsonl`, one file per run, every outcome including failures), reducer library, `REPORT.md`, `front.json` |

Run locally: `./run_search.sh HOURS WORKERS` (installs yosys/iverilog if missing). Light tests: `pytest chip-design-engine/v2/tests`.

Continuous run (founder decision 2026-12-23): `.github/workflows/engine-search.yml` searches once a day for 5 hours
(01:17 UTC, or by hand: Actions tab -> engine-v2-search -> Run workflow). It resumes from the `engine-memory` branch
and saves back there, so the **live results are `chip-design-engine/v2/memory/REPORT.md` on the `engine-memory`
branch** and in each run's summary page. The `memory/` folder on `main` is only the seed from the first local runs.
GitHub disables scheduled workflows in a public repository after 60 days without activity: re-enable in the Actions tab.

# EXP-0003: First end-to-end mining flow on Bitcoin Core regtest

Date: 2026-11-27 · Code: `remote-mining/` + `software-backend/cpp/sha256d_engine.cpp`
Bitcoin Core 28.1 (official binary, SHA256SUMS verified), regtest = private local chain, no real value.
Reproduce: `python3 remote-mining/run_regtest_demo.py --bitcoind <path>/bitcoind --shares 5`

Flow: C++ SHA-256d engine (SHA-NI, 2 threads) -> SAVRAN Stratum V1 client -> SAVRAN test pool
(getblocktemplate, mining.notify, independent share validation) -> submitblock -> Bitcoin Core.

| Check | Result |
| --- | --- |
| Shares submitted / accepted / rejected | 5 / 5 / 0 |
| Blocks accepted by Bitcoin Core | 5 (height +5) |
| Tip coinbase pays our wallet address | yes |
| Coinbase tag `/SAVRAN/` in chain | yes |
| Pool rejects wrong nonce / duplicate / stale job | yes (unit tests) |

Label: functional end-to-end test on regtest. Not a hashrate benchmark, not a real-network result,
no revenue. Regtest difficulty is trivial, so every share was also a block.

Not run in CI on purpose (GitHub terms forbid cryptocurrency mining on Actions).
Next: testnet4 with a public test pool, then (founder approval) an authorised server on a real pool;
Stratum V2 adapter as a separate module.

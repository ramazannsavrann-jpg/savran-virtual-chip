---
name: native-miner-development
description: Building and measuring native SHA-256d miners (C/C++, SIMD, SHA-NI, GPU kernels) and the remote mining engine with Stratum V1/V2. Use for the software mining backend and pool connectivity.
---

# Native miner and Stratum

Modules: Stratum V1 client, Stratum V2 adapter (separate, never mixed), pool connection manager, job parser, header builder, SHA-256d engine, nonce search, share submission, accepted/rejected tracker, hashrate meter, worker monitor.
Stratum V1: JSON-RPC over TCP: mining.subscribe, mining.authorize, mining.set_difficulty, mining.notify, mining.submit. Coinbase = coinb1 + extranonce1 + extranonce2 + coinb2; merkle root from coinbase hash and branch.
Order of testing: golden vectors -> regtest (Bitcoin Core) -> testnet -> authorised server on a real pool.
Never mine on GitHub Actions or any provider whose terms forbid it. Report real hash/s, accepted/rejected shares and cost, labelled as measurements of the named machine.

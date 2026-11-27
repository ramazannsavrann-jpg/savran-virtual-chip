"""End-to-end test: SAVRAN C++ engine -> Stratum V1 client -> SAVRAN test pool -> Bitcoin Core regtest.

regtest is a private local chain with trivial difficulty: no real coins, no real network.
Usage: python3 run_regtest_demo.py --bitcoind /path/to/bitcoind --shares 5
Writes runs/regtest_demo.json.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import btc_utils as bu  # noqa: E402
from stratum_client import StratumClient  # noqa: E402
from stratum_pool import RPC, Pool  # noqa: E402

ROOT = os.path.dirname(HERE)
ENGINE = os.path.join(ROOT, "software-backend", "cpp", "sha256d_engine")


def build_engine():
    flags = ["-O3", "-std=c++17", "-pthread"]
    if " sha_ni" in open("/proc/cpuinfo").read():
        flags += ["-msha", "-msse4.1"]
    subprocess.run(["g++", *flags, os.path.join(ROOT, "software-backend", "cpp", "sha256d_engine.cpp"),
                    "-o", ENGINE], check=True)
    return "shani" if "-msha" in flags else "scalar"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--bitcoind", required=True)
    ap.add_argument("--shares", type=int, default=5)
    ap.add_argument("--difficulty", type=float, default=0.001)
    ap.add_argument("--rpcport", type=int, default=18943)
    ap.add_argument("--stratum-port", type=int, default=3343)
    args = ap.parse_args()

    impl = build_engine()
    datadir = tempfile.mkdtemp(prefix="savran_regtest_")
    proc = subprocess.Popen([args.bitcoind, "-regtest", f"-datadir={datadir}", f"-rpcport={args.rpcport}",
                             "-listen=0", "-server=1", "-fallbackfee=0.0001", "-printtoconsole=0"])
    stop = threading.Event()
    try:
        cookie = os.path.join(datadir, "regtest", ".cookie")
        rpc = RPC(f"http://127.0.0.1:{args.rpcport}", cookie)
        for _ in range(60):
            try:
                if os.path.exists(cookie):
                    rpc.call("getblockchaininfo")
                    break
            except Exception:
                pass
            time.sleep(1)
        rpc.call("createwallet", "savran")
        address = rpc.call("getnewaddress")
        spk = bytes.fromhex(rpc.call("getaddressinfo", address)["scriptPubKey"])
        rpc.call("generatetoaddress", 1, address)  # leave initial block download
        start_height = rpc.call("getblockcount")

        pool = Pool(rpc, spk, args.difficulty, args.stratum_port)
        threading.Thread(target=pool.serve, args=(stop,), daemon=True).start()
        time.sleep(0.5)

        client = StratumClient("127.0.0.1", args.stratum_port, "savran.worker1", ENGINE, impl, os.cpu_count() or 1)
        client.connect()
        t0 = time.time()
        for i in range(args.shares):
            client.mine_one_share(i)
        elapsed = time.time() - t0
        end_height = rpc.call("getblockcount")

        # Check the last block really is ours: its coinbase pays our address.
        tip = rpc.call("getblock", rpc.call("getbestblockhash"), 2)
        cb_out = tip["tx"][0]["vout"][0]["scriptPubKey"]["hex"]
        result = {
            "experiment": "EXP-0003-regtest-stratum",
            "network": "regtest (local, no real value)",
            "engine_impl": impl,
            "threads": os.cpu_count(),
            "pool_difficulty": args.difficulty,
            "client": client.stats,
            "pool": pool.stats,
            "blocks_added": end_height - start_height,
            "tip_coinbase_pays_us": cb_out == spk.hex(),
            "tip_coinbase_tag": "/SAVRAN/" in bytes.fromhex(tip["tx"][0]["vin"][0]["coinbase"]).decode("latin1"),
            "elapsed_s": round(elapsed, 3),
            "label": "measured on regtest (functional end-to-end test, not a hashrate benchmark)",
        }
        os.makedirs(os.path.join(ROOT, "runs"), exist_ok=True)
        with open(os.path.join(ROOT, "runs", "regtest_demo.json"), "w") as fh:
            json.dump(result, fh, indent=2)
        print(json.dumps(result, indent=2))
        ok = (pool.stats["accepted"] == args.shares and pool.stats["rejected"] == 0
              and result["blocks_added"] == args.shares and result["tip_coinbase_pays_us"])
        return 0 if ok else 1
    finally:
        stop.set()
        try:
            RPC(f"http://127.0.0.1:{args.rpcport}", os.path.join(datadir, "regtest", ".cookie")).call("stop")
        except Exception:
            proc.terminate()
        proc.wait(timeout=60)
        shutil.rmtree(datadir, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())

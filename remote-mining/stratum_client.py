"""SAVRAN Stratum V1 miner client. Hashing is done by the native C++ engine (software backend).

Flow: subscribe -> authorize -> set_difficulty / notify -> build coinbase, merkle root and header
-> engine scans nonces against the share target -> mining.submit -> track accepted/rejected.
Use only with pools/networks where you are allowed to mine (regtest/testnet first).
"""

from __future__ import annotations

import json
import socket
import struct
import subprocess
import time

import btc_utils as bu


class StratumClient:
    def __init__(self, host: str, port: int, worker: str, engine: str, impl: str = "shani", threads: int = 2):
        self.sock = socket.create_connection((host, port), timeout=30)
        self.f = self.sock.makefile("rwb")
        self.worker = worker
        self.engine, self.impl, self.threads = engine, impl, threads
        self.msg_id = 0
        self.en1 = b""
        self.en2_size = 4
        self.difficulty = 1.0
        self.job = None
        self.stats = {"submitted": 0, "accepted": 0, "rejected": 0, "hashes": 0, "seconds": 0.0}

    def send(self, method: str, params: list) -> int:
        self.msg_id += 1
        self.f.write((json.dumps({"id": self.msg_id, "method": method, "params": params}) + "\n").encode())
        self.f.flush()
        return self.msg_id

    def read(self) -> dict:
        line = self.f.readline()
        if not line:
            raise ConnectionError("pool closed connection")
        return json.loads(line)

    def handle_notification(self, msg: dict):
        if msg.get("method") == "mining.set_difficulty":
            self.difficulty = float(msg["params"][0])
        elif msg.get("method") == "mining.notify":
            p = msg["params"]
            self.job = {"id": p[0], "prevhash_internal": bu.swap_words(bytes.fromhex(p[1])),
                        "coinb1": bytes.fromhex(p[2]), "coinb2": bytes.fromhex(p[3]),
                        "branch": [bytes.fromhex(b) for b in p[4]], "version": int(p[5], 16),
                        "nbits": int(p[6], 16), "ntime": int(p[7], 16)}

    def wait_result(self, want_id: int) -> dict:
        while True:
            msg = self.read()
            if msg.get("id") == want_id and "result" in msg:
                return msg
            self.handle_notification(msg)

    def connect(self):
        r = self.wait_result(self.send("mining.subscribe", ["savran-miner/0.1"]))
        self.en1 = bytes.fromhex(r["result"][1])
        self.en2_size = r["result"][2]
        r = self.wait_result(self.send("mining.authorize", [self.worker, "x"]))
        if not r["result"]:
            raise RuntimeError("authorize failed")
        while self.job is None:
            self.handle_notification(self.read())

    def mine_one_share(self, en2_counter: int, chunk: int = 1 << 24) -> bool:
        """Search nonces for the current job; submit the first share found. Returns accepted?"""
        job = self.job
        en2 = struct.pack(">I", en2_counter)[-self.en2_size:]
        coinbase = job["coinb1"] + self.en1 + en2 + job["coinb2"]
        root = bu.merkle_root(bu.dsha(coinbase), job["branch"])
        header = bu.build_header(job["version"], job["prevhash_internal"], root, job["ntime"], job["nbits"], 0)
        target_hex = f"{bu.difficulty_to_target(self.difficulty):064x}"
        start = 0
        while start < (1 << 32):
            t0 = time.time()
            out = subprocess.run([self.engine, "scan", header.hex(), str(start), str(chunk), self.impl,
                                  str(self.threads), target_hex, "1"], capture_output=True, text=True, check=True)
            self.stats["seconds"] += time.time() - t0
            hits = out.stdout.split()
            self.stats["hashes"] += chunk if not hits else (int(hits[0]) - start + 1)
            if hits:
                nonce = int(hits[0])
                mid = self.send("mining.submit", [self.worker, job["id"], en2.hex(),
                                                  f"{job['ntime']:08x}", f"{nonce:08x}"])
                self.stats["submitted"] += 1
                r = self.wait_result(mid)
                if r["result"]:
                    self.stats["accepted"] += 1
                else:
                    self.stats["rejected"] += 1
                # Any new job sent before the answer was already handled inside wait_result.
                return bool(r["result"])
            start += chunk
        return False

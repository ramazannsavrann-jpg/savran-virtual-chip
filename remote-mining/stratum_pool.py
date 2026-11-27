"""Minimal Stratum V1 pool for testing SAVRAN miners against Bitcoin Core (regtest/testnet only).

Gets work with getblocktemplate, sends mining.notify, validates every mining.submit
independently (full SHA-256d + 256-bit compare), counts accepted/rejected shares, and submits
a block with submitblock when a share also meets the network target.
This is a test pool, not a production pool.
"""

from __future__ import annotations

import json
import os
import socket
import struct
import threading
import time
import urllib.request
import base64

import btc_utils as bu


class RPC:
    def __init__(self, url: str, cookie_path: str):
        self.url = url
        self.cookie_path = cookie_path

    def call(self, method: str, *params):
        auth = base64.b64encode(open(self.cookie_path, "rb").read().strip()).decode()
        req = urllib.request.Request(self.url, data=json.dumps(
            {"jsonrpc": "1.0", "id": 1, "method": method, "params": list(params)}).encode(),
            headers={"Authorization": "Basic " + auth, "Content-Type": "application/json"})
        try:
            resp = json.loads(urllib.request.urlopen(req, timeout=30).read())
        except urllib.error.HTTPError as e:  # bitcoind returns 500 with a JSON error body
            resp = json.loads(e.read())
        if resp.get("error"):
            raise RuntimeError(f"{method}: {resp['error']}")
        return resp["result"]


class Pool:
    EN1_SIZE = 4
    EN2_SIZE = 4

    def __init__(self, rpc: RPC, payout_script: bytes, difficulty: float, port: int):
        self.rpc = rpc
        self.payout_script = payout_script
        self.difficulty = difficulty
        self.share_target = bu.difficulty_to_target(difficulty)
        self.port = port
        self.jobs: dict[str, dict] = {}
        self.job_counter = 0
        self.stats = {"accepted": 0, "rejected": 0, "blocks": 0, "reject_reasons": {}}
        self.lock = threading.Lock()
        self.seen: set = set()

    # ------------------------------------------------------------ work
    def new_job(self) -> dict:
        tpl = self.rpc.call("getblocktemplate", {"rules": ["segwit"]})
        if tpl["transactions"]:
            raise RuntimeError("test pool supports empty templates only (regtest)")
        coinb1, coinb2 = bu.coinbase_parts(tpl["height"], tpl["coinbasevalue"], self.payout_script,
                                           self.EN1_SIZE, self.EN2_SIZE)
        self.job_counter += 1
        job = {
            "id": f"{self.job_counter:x}",
            "prevhash_internal": bytes.fromhex(tpl["previousblockhash"])[::-1],
            "coinb1": coinb1, "coinb2": coinb2, "branch": [],
            "version": tpl["version"], "nbits": int(tpl["bits"], 16), "ntime": tpl["curtime"],
            "net_target": int(tpl["target"], 16), "height": tpl["height"],
        }
        self.jobs[job["id"]] = job
        return job

    def notify_msg(self, job: dict, clean: bool) -> dict:
        return {"id": None, "method": "mining.notify", "params": [
            job["id"], bu.swap_words(job["prevhash_internal"]).hex(), job["coinb1"].hex(), job["coinb2"].hex(),
            [b.hex() for b in job["branch"]], f"{job['version']:08x}", f"{job['nbits']:08x}",
            f"{job['ntime']:08x}", clean]}

    # ------------------------------------------------------------ share check
    def check_share(self, en1: bytes, params: list) -> tuple[bool, str]:
        _worker, job_id, en2_hex, ntime_hex, nonce_hex = params[:5]
        job = self.jobs.get(job_id)
        if job is None:
            return False, "stale-job"
        key = (job_id, en2_hex, ntime_hex, nonce_hex)
        if key in self.seen:
            return False, "duplicate"
        self.seen.add(key)
        en2 = bytes.fromhex(en2_hex)
        if len(en2) != self.EN2_SIZE:
            return False, "bad-extranonce2-size"
        coinbase = job["coinb1"] + en1 + en2 + job["coinb2"]
        root = bu.merkle_root(bu.dsha(coinbase), job["branch"])
        header = bu.build_header(job["version"], job["prevhash_internal"], root,
                                 int(ntime_hex, 16), job["nbits"], int(nonce_hex, 16))
        h = bu.hash_int(header)
        if h > self.share_target:
            return False, "low-difficulty"
        if h <= job["net_target"]:
            block = header + bu.varint(1) + coinbase
            result = self.rpc.call("submitblock", block.hex())
            if result is None:
                self.stats["blocks"] += 1
            else:
                self.stats["reject_reasons"]["block:" + str(result)] = \
                    self.stats["reject_reasons"].get("block:" + str(result), 0) + 1
        return True, "ok"

    # ------------------------------------------------------------ server
    def serve(self, stop: threading.Event):
        srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind(("127.0.0.1", self.port))
        srv.listen(4)
        srv.settimeout(0.5)
        while not stop.is_set():
            try:
                conn, _ = srv.accept()
            except socket.timeout:
                continue
            threading.Thread(target=self.handle, args=(conn, stop), daemon=True).start()
        srv.close()

    def handle(self, conn: socket.socket, stop: threading.Event):
        en1 = os.urandom(self.EN1_SIZE)
        f = conn.makefile("rwb")

        def send(obj):
            f.write((json.dumps(obj) + "\n").encode())
            f.flush()

        conn.settimeout(1.0)
        while not stop.is_set():
            try:
                line = f.readline()
            except (socket.timeout, OSError):
                continue
            if not line:
                break
            msg = json.loads(line)
            method, mid = msg.get("method"), msg.get("id")
            if method == "mining.subscribe":
                send({"id": mid, "result": [[["mining.notify", "savran"]], en1.hex(), self.EN2_SIZE], "error": None})
            elif method == "mining.authorize":
                send({"id": mid, "result": True, "error": None})
                send({"id": None, "method": "mining.set_difficulty", "params": [self.difficulty]})
                send(self.notify_msg(self.new_job(), True))
            elif method == "mining.submit":
                with self.lock:
                    ok, reason = self.check_share(en1, msg["params"])
                    if ok:
                        self.stats["accepted"] += 1
                    else:
                        self.stats["rejected"] += 1
                        self.stats["reject_reasons"][reason] = self.stats["reject_reasons"].get(reason, 0) + 1
                if ok:  # new tip after a block: give fresh work before the answer
                    send(self.notify_msg(self.new_job(), True))
                send({"id": mid, "result": ok, "error": None if ok else [23, reason, None]})
            else:
                send({"id": mid, "result": None, "error": [20, "unsupported", None]})
        conn.close()

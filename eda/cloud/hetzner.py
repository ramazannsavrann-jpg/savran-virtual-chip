#!/usr/bin/env python3
"""One-shot Hetzner PNR server helper (no secrets in the repo).

The Hetzner token is read only from the HCLOUD_TOKEN environment variable and never printed.
Templates put no credential on the server (public repo cloned over HTTPS, results served over HTTP).

  hetzner.py list
  hetzner.py create --name N --type cpx62 --location hel1 --template eda/asap7/cloud_asap7.sh \
      --set REF=asap7-3 --set CONFIG=miner_ab_n4 ...
  hetzner.py delete --id 123   (waits until the API no longer lists the server)

Rules (founder, 2026-12-01): at most 3 servers at once, no time limit; delete a server only when its results are
in the repo or it failed for good; total spend <= 10 EUR/day; never mining.
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request

API = "https://api.hetzner.cloud/v1"
MAX_SERVERS = 3  # founder rule 2026-12-01: at most 3 at once, no time limit, daily spend <= 10 EUR


def call(method, path, body=None):
    tok = os.environ.get("HCLOUD_TOKEN")
    if not tok:
        sys.exit("HCLOUD_TOKEN is not set")
    req = urllib.request.Request(API + path, method=method,
                                 data=None if body is None else json.dumps(body).encode(),
                                 headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            raw = r.read()
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        sys.exit(f"API {method} {path}: HTTP {e.code} {e.read().decode()[:300]}")


def servers():
    return call("GET", "/servers")["servers"]


def cmd_list(_):
    s = servers()
    for x in s:
        print(x["id"], x["name"], x["status"], x["server_type"]["name"], x["created"])
    print(f"{len(s)} server(s)")


def cmd_create(a):
    if len(servers()) >= MAX_SERVERS:
        sys.exit(f"refusing: {MAX_SERVERS} servers already exist (founder limit)")
    ud = open(a.template).read()
    if "__DEPLOY_KEY__" in ud:
        sys.exit("refusing: templates must not carry a credential (user data is readable from the server metadata)")
    for kv in a.set:
        k, v = kv.split("=", 1)
        ud = ud.replace(f"__{k}__", v)
<<<<<<< HEAD
    left = [t for t in ("__REF__", "__CONFIG__", "__RESULTS__", "__SWAP_GB__", "__TIMEOUT__", "__NICK__", "__TRACE__", "__AB_N__", "__POINTS__", "__UTILS__") if t in ud]
=======
    left = [t for t in ("__REF__", "__CONFIG__", "__RESULTS__", "__SWAP_GB__", "__TIMEOUT__", "__NICK__", "__TRACE__", "__AB_N__") if t in ud]
>>>>>>> origin/main
    if left:
        sys.exit(f"unfilled placeholders: {left}")
    r = call("POST", "/servers", {"name": a.name, "server_type": a.type, "location": a.location,
                                  "image": "ubuntu-24.04", "user_data": ud, "start_after_create": True,
                                  "labels": {"project": "savran", "job": a.name}})
    s = r["server"]
    print("created", s["id"], s["name"], s["status"], s["created"], s["public_net"]["ipv4"]["ip"])


def cmd_delete(a):
    call("DELETE", f"/servers/{a.id}")
    for _ in range(60):
        if not any(x["id"] == a.id for x in servers()):
            print(f"deleted {a.id}: verified, API lists {len(servers())} server(s)")
            return
        time.sleep(5)
    sys.exit(f"server {a.id} still listed after delete")


def main():
    p = argparse.ArgumentParser()
    sp = p.add_subparsers(dest="cmd", required=True)
    sp.add_parser("list").set_defaults(f=cmd_list)
    c = sp.add_parser("create")
    c.add_argument("--name", required=True)
    c.add_argument("--type", default="cpx62")
    c.add_argument("--location", default="hel1")
    c.add_argument("--template", required=True)
    c.add_argument("--set", action="append", default=[])
    c.set_defaults(f=cmd_create)
    d = sp.add_parser("delete")
    d.add_argument("--id", type=int, required=True)
    d.set_defaults(f=cmd_delete)
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Minimal Etherscan-V2-JSONRPC-proxy helper: selectors, role hashes, eth_call, eth_getLogs, rate-limited.

Requires an Etherscan V2 API key (https://etherscan.io/apis) in the ETHERSCAN_API_KEY
env var. Etherscan V2 uses one API key across all supported chains, selected via the
`chainid` parameter on every call (1 = Ethereum mainnet, used throughout this repo).
"""
import os, sys, json, time, urllib.request, urllib.parse
from Crypto.Hash import keccak

EK = os.environ.get("ETHERSCAN_API_KEY", "")
BASE = "https://api.etherscan.io/v2/api"
_last_call = [0.0]

def _keccak(b: bytes) -> bytes:
    k = keccak.new(digest_bits=256)
    k.update(b)
    return k.digest()

def selector(sig: str) -> str:
    return "0x" + _keccak(sig.encode()).hex()[:8]

def role_hash(name: str) -> str:
    return "0x" + _keccak(name.encode()).hex()

def event_topic(sig: str) -> str:
    return "0x" + _keccak(sig.encode()).hex()

def _throttle():
    now = time.time()
    dt = now - _last_call[0]
    if dt < 0.4:
        time.sleep(0.4 - dt)
    _last_call[0] = time.time()

def rpc(chainid: int, params: dict, retries=6):
    q = dict(params)
    q["chainid"] = chainid
    q["apikey"] = EK
    url = BASE + "?" + urllib.parse.urlencode(q)
    for attempt in range(retries):
        _throttle()
        try:
            with urllib.request.urlopen(url, timeout=30) as resp:
                data = json.loads(resp.read().decode())
        except Exception as e:
            time.sleep(1)
            continue
        if isinstance(data, dict) and data.get("message") == "NOTOK" and "rate limit" in str(data.get("result","")).lower():
            time.sleep(1.2)
            continue
        return data
    return data

def eth_call(chainid: int, to: str, data: str, tag="latest"):
    r = rpc(chainid, {"module":"proxy","action":"eth_call","to":to,"data":data,"tag":tag})
    return r.get("result")

def eth_call_from(chainid: int, to: str, data: str, frm: str, tag="latest"):
    # Etherscan proxy eth_call doesn't take 'from' directly in older docs, but v2 supports extra params passthrough
    r = rpc(chainid, {"module":"proxy","action":"eth_call","to":to,"data":data,"from":frm,"tag":tag})
    return r.get("result")

def get_storage_at(chainid: int, addr: str, slot: str, tag="latest"):
    r = rpc(chainid, {"module":"proxy","action":"eth_getStorageAt","address":addr,"position":slot,"tag":tag})
    return r.get("result")

def get_code(chainid: int, addr: str, tag="latest"):
    r = rpc(chainid, {"module":"proxy","action":"eth_getCode","address":addr,"tag":tag})
    return r.get("result")

def get_logs(chainid: int, address: str, topics: list, fromBlock="0x0", toBlock="latest"):
    params = {"module":"logs","action":"getLogs","address":address,"fromBlock":fromBlock,"toBlock":toBlock}
    for i, t in enumerate(topics):
        if t is not None:
            params[f"topic{i}"] = t
    r = rpc(chainid, params)
    return r.get("result")

def decode_addr(word_hex: str) -> str:
    if word_hex is None:
        return None
    h = word_hex[2:] if word_hex.startswith("0x") else word_hex
    return "0x" + h[-40:]

def decode_uint(word_hex: str) -> int:
    if word_hex is None:
        return None
    return int(word_hex, 16)

def encode_addr_arg(addr: str) -> str:
    h = addr[2:] if addr.startswith("0x") else addr
    return h.rjust(64, "0")

def encode_uint_arg(n: int) -> str:
    return format(n, "x").rjust(64, "0")

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "selector":
        print(selector(sys.argv[2]))
    elif cmd == "role":
        print(role_hash(sys.argv[2]))
    elif cmd == "topic":
        print(event_topic(sys.argv[2]))

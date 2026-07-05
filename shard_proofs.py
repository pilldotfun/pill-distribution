"""Stream the 12GB merkle tree JSON and shard per-wallet claim proofs into
small static files servable from a CDN: proofs/<first-2-chars>.json
Each shard: { "<wallet>": {"amount": <unlocked raw u64 str>, "proof": ["<b64 32B>", ...]} }
"""
import ijson, json, base64, os
import base58
from collections import defaultdict

SRC = r"C:\Users\cazix\pfun-airdrop\merkle_tree_final.json"
OUT_DIR = r"C:\Users\cazix\pfun-airdrop\proofs"
os.makedirs(OUT_DIR, exist_ok=True)

def to_b58(v):
    if isinstance(v, str):
        return v
    return base58.b58encode(bytes(v)).decode()

def to_b64(arr32):
    return base64.b64encode(bytes(arr32)).decode()

shards = defaultdict(dict)
root = None
meta = {}
count = 0

with open(SRC, "rb") as f:
    parser = ijson.parse(f)
    # stream: capture scalars for meta, and build nodes incrementally
    cur = None
    cur_proof = []
    cur_claimant = None
    cur_amount = None
    root_bytes = []
    in_root = False
    prefix_stack = []
    for prefix, event, value in parser:
        if prefix == "merkle_root.item":
            root_bytes.append(value)
        elif prefix == "max_total_claim" and event == "number":
            meta["max_total_claim"] = str(value)
        elif prefix == "max_num_nodes" and event == "number":
            meta["max_num_nodes"] = int(value)
        elif prefix == "tree_nodes.item" and event == "start_map":
            cur_proof, cur_claimant, cur_amount = [], None, 0
            cur_proof_item = None
        elif prefix == "tree_nodes.item.claimant.item":
            if cur_claimant is None:
                cur_claimant = []
            cur_claimant.append(value)
        elif prefix == "tree_nodes.item.claimant" and event == "string":
            cur_claimant = value
        elif prefix.startswith("tree_nodes.item.proof.item.item"):
            cur_proof[-1].append(value)
        elif prefix == "tree_nodes.item.proof.item" and event == "start_array":
            cur_proof.append([])
        elif prefix == "tree_nodes.item.total_unlocked_staker" and event == "number":
            cur_amount = int(value)
        elif prefix == "tree_nodes.item" and event == "end_map":
            addr = to_b58(cur_claimant)
            shards[addr[:2]][addr] = {
                "amount": str(cur_amount),
                "proof": [to_b64(p) for p in cur_proof],
            }
            count += 1
            if count % 100000 == 0:
                print(f"processed {count:,}", flush=True)

meta["merkle_root_b64"] = base64.b64encode(bytes(root_bytes)).decode()
meta["merkle_root_bytes"] = root_bytes
meta["wallets"] = count
meta["shard_count"] = len(shards)

for pfx, claims in shards.items():
    # windows-safe filename: base58 is case-sensitive; encode case via '_' marker
    safe = "".join(c + "_" if c.isupper() else c for c in pfx)
    with open(os.path.join(OUT_DIR, f"{safe}.json"), "w") as g:
        json.dump(claims, g, separators=(",", ":"))

with open(os.path.join(OUT_DIR, "_meta.json"), "w") as g:
    json.dump(meta, g, indent=2)

total_mb = sum(os.path.getsize(os.path.join(OUT_DIR, p)) for p in os.listdir(OUT_DIR)) / 1e6
print(f"done: {count:,} wallets, {len(shards)} shards, {total_mb:,.0f} MB total")

"""E2E cryptographic verification: for sampled wallets, rebuild the exact bytes the
claim site submits (amount_unlocked, amount_locked=0, proof) and verify them against
the merkle root using the on-chain program's exact algorithm (new_claim.rs + verify/src/lib.rs):
  inner = sha256(pubkey || u64le(unlocked) || u64le(locked))
  leaf  = sha256(0x00 || inner)
  step  = sha256(0x01 || min(a,b) || max(a,b))
"""
import json, os, random, base64, hashlib, csv
import base58

PROOFS = r"C:\Users\cazix\pfun-airdrop\proofs"
ALLOC = r"C:\Users\cazix\OneDrive\Desktop\Airdrop Pfun\allocations_proportional.csv"
POOL = 793_100_000
DECIMALS = 6
SAMPLE_SHARDS = 200
PER_SHARD = 12
MUST_CHECK = [
    "CyaE1VxvBrahnPWkqm5VsdCvyS2QmNht2UFrKJHga54o",  # Cented
    "2fg5QD1eD7rzNNCsvnhmXFm5hqNgwTTG8p7kQ6f3rx6f",  # Cupsey
    "DNfuF1L62WWyW3pNakVkyGGFzVVhj4Yr52jSmdTyeBHm",  # Gake
]

meta = json.load(open(os.path.join(PROOFS, "_meta.json")))
ROOT = bytes(meta["merkle_root_bytes"])

def sha(*parts):
    h = hashlib.sha256()
    for p in parts:
        h.update(p)
    return h.digest()

def verify(wallet: str, amount: int, proof_b64: list) -> bool:
    inner = sha(base58.b58decode(wallet), amount.to_bytes(8, "little"), (0).to_bytes(8, "little"))
    node = sha(b"\x00", inner)
    for p64 in proof_b64:
        el = base64.b64decode(p64)
        node = sha(b"\x01", node, el) if node <= el else sha(b"\x01", el, node)
    return node == ROOT

def shard_for(addr):
    return "".join(c + "_" if c.isupper() else c for c in addr[:2]) + ".json"

# expected amounts come from the final combined CSV (traders 743.1M + ansem 50M)
expected = {}
with open(r"C:\Users\cazix\pfun-airdrop\airdrop_final.csv", newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        expected[row["pubkey"]] = int(row["amount_unlocked"]) * 10**DECIMALS  # raw units

random.seed(42)
files = [f for f in os.listdir(PROOFS) if f.endswith(".json") and f != "_meta.json"]
ok = fail = amt_mismatch = 0

def check(wallet, entry):
    global ok, fail, amt_mismatch
    amount = int(entry["amount"])
    if expected.get(wallet) != amount:
        amt_mismatch += 1
        print(f"AMOUNT MISMATCH {wallet}: shard={amount} csv={expected.get(wallet)}")
    if verify(wallet, amount, entry["proof"]):
        ok += 1
    else:
        fail += 1
        print(f"PROOF FAIL {wallet}")

for fname in random.sample(files, SAMPLE_SHARDS):
    shard = json.load(open(os.path.join(PROOFS, fname)))
    for wallet in random.sample(list(shard.keys()), min(PER_SHARD, len(shard))):
        check(wallet, shard[wallet])

for wallet in MUST_CHECK:
    shard = json.load(open(os.path.join(PROOFS, shard_for(wallet))))
    check(wallet, shard[wallet])

print(f"\nverified: {ok} proofs OK, {fail} failed, {amt_mismatch} amount mismatches")
print(f"root: {meta['merkle_root_b64']}")
print("VERDICT:", "PASS - site proofs reproduce the on-chain root exactly" if fail == 0 and amt_mismatch == 0 else "FAIL")

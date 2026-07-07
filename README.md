# $PILL — The Overdue Distribution

The community-run airdrop pump.fun never shipped. This repository is the complete,
reproducible record of who gets what and why. Claim at **https://pill.fun**.

## The numbers

| | |
|---|---|
| Total allocated | **792,121,613 PILL** (of the 793,100,000 bonding-curve supply) |
| Recipients | **1,136,728 wallets** |
| Merkle root | `xl87W6XWlEtSuIzGbSIIg31qU+dcPrcFprLDoazTenw=` (base64, 32 bytes) |
| Claim program | [`45CwCAHJ9WzrfUXmH2bwgT9oJwnNg8MTQZ2Go4MexGT4`](https://solscan.io/account/45CwCAHJ9WzrfUXmH2bwgT9oJwnNg8MTQZ2Go4MexGT4) — Jito's audited merkle-distributor design, ported to Token-2022; upgrade authority burned (immutable) |
| Claim window | 30 days from launch; unclaimed tokens are clawed back on-chain |

## Eligibility

**Leg 1 — pump.fun traders (742,145,161 PILL, 1,098,149 wallets).**
Pro-rata by lifetime SOL trading volume on pump.fun-deployed tokens across the bonding
curve, Raydium (graduated pools), PumpSwap, Orca and Meteora, from platform inception
(Jan 2024) to the snapshot (mid-2026). The list is the top wallets by volume; the cutoff
landed at 271 SOL traded. Removed: known routers/aggregator infrastructure (Jupiter tip
accounts, OKX DEX routers), exchanges, MEV/sandwich bots, market makers, and
high-frequency bots in the top decile (>250k trades, >1,000 trades per active day, or
micro-trade spam) — with publicly-known trader (KOL) wallets whitelisted from bot rules.

**Leg 2 — Ansem token holders (49,976,452 PILL, 47,140 wallets).**
5% of total supply to holders of
[`9cRCn9rGT8V2imeM2BaKs13yhMEais3ruM3rPvTGpump`](https://solscan.io/token/9cRCn9rGT8V2imeM2BaKs13yhMEais3ruM3rPvTGpump),
pro-rata by holdings at a frozen snapshot (see `ansem_snapshot.json`). Excluded:
liquidity pools / program-owned vaults (off-curve owners), burn addresses, and dust
(<$10 of the token at $0.3036). The snapshot is already taken — buying now changes nothing.

Wallets on both legs receive both amounts in a single claim.

## Files

- `allocations.csv` — every wallet and its exact allocation (whole PILL; 6-decimals on-chain)
- `ansem_snapshot.json` — the frozen Ansem-holder snapshot (per-wallet balances)
- `build_allocation.py` — combines the two legs into `allocations.csv`
- `shard_proofs.py` — splits the merkle tree into the per-wallet proof files served by pill.fun
- `verify_proofs.py` — re-verifies proofs against the root using the on-chain program's exact
  algorithm (SHA-256; leaf = `H(0x00 || H(claimant || amount_unlocked_le || amount_locked_le))`,
  branch = `H(0x01 || min(a,b) || max(a,b))`)

The proof files themselves (1.2 GB, 3,365 shards) are served publicly at
`https://pub-5958c8611d9a432ebabe317e7452f757.r2.dev/v2/<first-2-chars-of-address>.json`
(uppercase letters are followed by `_` in filenames).

## Verify it yourself

1. Recompute any wallet's proof against the root: fetch its shard, hash per the algorithm
   above (`verify_proofs.py` does this for a random sample plus known wallets).
2. Check that `allocations.csv` sums to 792,121,613 and contains 1,136,728 rows.
3. At launch: read the distributor account on-chain and confirm its root equals the one
   above. The program recomputes every proof at claim time — an allocation not in this
   list cannot be paid, and no allocation can be altered without changing the root.

## Trust model

There isn't one you have to take on faith. The claim program is
[Jito's audited merkle-distributor](https://github.com/jito-foundation/distributor) design,
ported to the Token-2022 standard (pump.fun's mint standard) with no change to the claim,
verification, or clawback logic. Its upgrade authority is **burned** — the code can never be
changed, by anyone, including us. The merkle root fixes every allocation; a wallet not on the
published list cannot be paid, and no amount can be altered without changing the root. Unclaimed
tokens return to the project wallet automatically after the 30-day window. This repository lets
anyone recompute everything from scratch.

No promises, only proofs.

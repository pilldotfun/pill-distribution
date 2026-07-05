"""Combined airdrop: 743.1M PILL to pump.fun traders (pro-rata by volume)
+ 50M PILL to Ansem token holders (pro-rata by holdings, $10 dust floor).
Overlapping wallets get both, summed into one claim."""
import csv, json

TRADER_POOL = 743_100_000
ANSEM_POOL = 50_000_000
ANSEM_PRICE = 0.3036  # USD at snapshot
DUST_USD = 10.0
DUST_TOKENS = DUST_USD / ANSEM_PRICE  # ~32.9 tokens

ALLOC = r"C:\Users\cazix\OneDrive\Desktop\Airdrop Pfun\allocations_proportional.csv"
HOLDERS = r"C:\Users\cazix\pfun-airdrop\ansem_holders.json"
BLOCKLIST = r"C:\Users\cazix\AppData\Local\Temp\claude\C--Users-cazix\f00df2a2-f203-4ae2-8eb3-f3439e82a65b\scratchpad\platform_wallets.csv"
OUT = r"C:\Users\cazix\pfun-airdrop\airdrop_final.csv"

blocked = set()
try:
    with open(BLOCKLIST, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            blocked.add(row["address"].strip())
except FileNotFoundError:
    print("WARNING: platform blocklist not found — skipping exchange filter for holders")

# trader leg
amounts = {}
with open(ALLOC, newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        amt = int(row["share_ppb"]) * TRADER_POOL // 1_000_000_000
        amounts[row["wallet"]] = max(amt, 1)
trader_total = sum(amounts.values())
trader_wallets = len(amounts)

# ansem leg
data = json.load(open(HOLDERS, encoding="utf-8"))
holders = {w: bal for w, bal in data["holders"].items() if bal >= DUST_TOKENS and w not in blocked}
dusted = len(data["holders"]) - len(holders)
held_total = sum(holders.values())
ansem_total = 0
overlap = 0
for w, bal in holders.items():
    amt = int(bal / held_total * ANSEM_POOL)
    if amt < 1:
        amt = 1
    ansem_total += amt
    if w in amounts:
        overlap += 1
        amounts[w] += amt
    else:
        amounts[w] = amt

with open(OUT, "w", newline="", encoding="utf-8") as g:
    w = csv.writer(g)
    w.writerow(["pubkey", "amount_unlocked", "amount_locked", "category"])
    for wallet, amt in amounts.items():
        w.writerow([wallet, amt, 0, "Staker"])

grand = sum(amounts.values())
print(f"traders: {trader_wallets:,} wallets, {trader_total:,} PILL")
print(f"ansem holders qualifying: {len(holders):,} (dust-floored out: {dusted:,}) -> {ansem_total:,} PILL")
print(f"overlap (both lists): {overlap:,} wallets")
print(f"TOTAL: {len(amounts):,} wallets, {grand:,} PILL (of 793,100,000; dust kept: {793_100_000 - grand:,})")

import csv

p = "eval/e2e_s600_multi.csv"
rows = list(csv.DictReader(open(p, encoding="utf-8-sig")))
fields = list(rows[0])
fix = {
    "Q31": ("partial", "State and National Commission correct; cites s.58 instead of s.51; "
                       "omits 30-day appeal deadline and 50% deposit; s.51 not retrieved"),
    "Q37": ("partial", "conclusions correct; first part rests on s.65 (service of notice) instead of "
                       "s.38(4); invented 'Consumer Protection (Amendment) Act 2019' title; s.38 not retrieved"),
}
for r in rows:
    if r["id"] in fix:
        r["score"], r["comment"] = fix[r["id"]]
with open(p, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    w.writerows(rows)
print("updated", sorted(fix))
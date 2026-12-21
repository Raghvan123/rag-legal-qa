import csv

p = "eval/e2e_final.csv"
rows = list(csv.DictReader(open(p, encoding="utf-8-sig")))
fields = list(rows[0])
fix = {
    "Q28": "says 40 days (s.11(3), third-party rule); s.7 gives 30 days; s.7 not retrieved",
    "Q30": "refused the whole two-part question; s.12 and s.14 not both retrieved",
    "Q31": "State and National Commission correct; cites s.52 instead of s.51; omits 30-day appeal deadline and 50% deposit; s.51 not retrieved",
}
for r in rows:
    if r["id"] in fix:
        r["comment"] = fix[r["id"]]
with open(p, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    w.writerows(rows)
print("updated", sorted(fix))
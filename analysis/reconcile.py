"""Independent reconciliation: recompute headline figures straight from source_data.xlsx (separate code path)
and compare with results.json and the numbers quoted in the report."""
import json, os, re, openpyxl
HERE = os.path.dirname(os.path.abspath(__file__))
wb = openpyxl.load_workbook(os.path.join(HERE, "source_data.xlsx"), read_only=True)
rows = list(wb["Visits"].iter_rows(min_row=2, values_only=True))
rows = [(tuple(r) + (None,) * 16)[:16] for r in rows if any(v is not None for v in r)]
uniq = list(dict.fromkeys(rows))  # exact-duplicate removal preserving order
st = lambda i, v: sum(1 for r in uniq if r[i] == v)
ind = dict(scheduled=len(uniq), done=st(8, "Done"), no_show=st(8, "No-show"), revisit=sum(1 for r in uniq if (r[9] or 0) >= 1),
           offers=sum(1 for r in uniq if r[11] is not None), bookings=sum(1 for r in uniq if r[12] is not None),
           registered=st(14, "Registered"), forfeited=st(14, "Forfeited"), pending=st(14, "Agreement pending"),
           unassigned_rm=sum(1 for r in uniq if not r[6]), feedback_blank_done=sum(1 for r in uniq if r[8] == "Done" and r[10] is None))
R = json.load(open(os.path.join(HERE, "results.json"))); T = R["totals"]
eng = dict(scheduled=T["scheduled"], done=T["done"], no_show=T["no_show"], revisit=T["revisit"], offers=T["offers"], bookings=T["bookings"],
           registered=T["registered"], forfeited=T["forfeited"], pending=T["pending"],
           unassigned_rm=next(x["scheduled"] for x in R["rm"] if x["group"] == "Unassigned"),
           feedback_blank_done=next(x["done"] for x in R["analyses"]["feedback_vs_conversion"] if x["group"] == "Not captured"))
ok = True
print(f"{'metric':22s}{'independent':>12s}{'engine':>10s}")
for k in ind:
    flag = "OK" if ind[k] == eng[k] else "MISMATCH"; ok &= flag == "OK"
    print(f"{k:22s}{ind[k]:>12}{eng[k]:>10}  {flag}")
# segment / CP sums reconcile to totals
cps = R["cp"]
for k in ("scheduled", "bookings", "registered", "forfeited"):
    s = sum(c[k] for c in cps); f = "OK" if s == T[k] else "MISMATCH"; ok &= f == "OK"; print(f"CP sum {k:14s}{s:>12}{T[k]:>10}  {f}")
for k in ("scheduled", "bookings"):
    for name, grp in (("locality", R["locality"]), ("rm", R["rm"])):
        s = sum(x[k] for x in grp); f = "OK" if s == T[k] else "MISMATCH"; ok &= f == "OK"; print(f"{name} sum {k:12s}{s:>12}{T[k]:>10}  {f}")
# report text spot-checks
rep = open(os.path.join(os.path.dirname(HERE), "outputs", "report.html"), encoding="utf-8").read()
for s in ["2,710", "133 bookings", "71 registrations", "26.8%", "17.8%", "48.6%", "0 from 461", "14.6%", "4.5%", "44%", "24%", "3.8%", "6.9%", "17.4%", "1,446", "443", "RM-01 3.0%", "0.59", "0.69", "31.7%", "68.3%"]:
    f = "OK" if s in rep else "MISSING"; ok &= f == "OK"; print(f"report contains {s!r:18s} {f}")
print("\nALL RECONCILED" if ok else "\nCHECK MISMATCHES")

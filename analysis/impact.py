"""Impact estimates for the 5-point action plan. All are scenario targets based on observed rates, not guaranteed outcomes."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, "results.json"))); V = json.load(open(os.path.join(HERE, "visits_clean.json")))
T = R["totals"]; done_to_book = T["done_to_booking"]; reg_res = T["reg_rate_resolved"]
out = {}
# 1. No-show: bring visits scheduled 3+ days after lead down to the 1-2 day no-show rate
lt = {g["group"]: g for g in R["analyses"]["lead_time_vs_status"]}
target_ns = lt["1-2 days"]["no_show_rate"]
extra_done = sum(lt[k]["scheduled"] * (lt[k]["no_show_rate"] - target_ns) for k in ("3-5 days", "6-7 days"))
out["a1"] = dict(visits_3plus=lt["3-5 days"]["scheduled"] + lt["6-7 days"]["scheduled"], target_ns=target_ns, extra_done=round(extra_done),
                 extra_bookings=round(extra_done * done_to_book, 1), extra_bookings_conservative=round(extra_done * done_to_book * 0.5, 1),
                 new_no_show_rate=round((T["no_show"] - extra_done) / T["scheduled"], 4))
bf = {g["group"]: g for g in R["analyses"]["budget_fit_vs_conversion"]}
low = bf["<0.90 (budget below listing)"]
out["a1"]["budget_short_visits"] = low["scheduled"]; out["a1"]["budget_short_rate"] = low["visit_to_booking"]
# rematch half of budget-short buyers to fitting inventory at the 0.90-1.00 rate
out["a1"]["rematch_extra_bookings"] = round(0.5 * low["scheduled"] * (bf["0.90-1.00"]["visit_to_booking"] - low["visit_to_booking"]), 1)
# 2. Feedback + revisit: revisit rate 30.4% -> 40% of done visits; attribute 50% of observed uplift (selection bias)
rv = {g["group"]: g for g in R["analyses"]["revisit_vs_conversion"]}
b0 = rv[0]["done_to_booking"]; brev = sum(rv[k]["bookings"] for k in (1, 2, 3)) / sum(rv[k]["done"] for k in (1, 2, 3))
extra_rev = (0.40 - T["revisit_rate"]) * T["done"]
out["a2"] = dict(revisit_rate=T["revisit_rate"], extra_revisits=round(extra_rev), uplift_pp=round(brev - b0, 4),
                 extra_bookings_full=round(extra_rev * (brev - b0), 1), extra_bookings_50pct=round(extra_rev * (brev - b0) * 0.5, 1),
                 fb_missing=next(g["done"] for g in R["analyses"]["feedback_vs_conversion"] if g["group"] == "Not captured"))
# 3. CP allocation: segment A closes half its gap to network rate; reallocate 10% of A visits to C/E CPs
A = [c for c in R["cp"] if "A. High volume, low conversion" in c["segments"]]
av = sum(c["scheduled"] for c in A); ab = sum(c["bookings"] for c in A)
EC = [c for c in R["cp"] if c["primary_segment"] in ("E. Consistent high performer", "C. Hidden high potential")]
ecv = sum(c["scheduled"] for c in EC); ecb = sum(c["bookings"] for c in EC)
gap_half = 0.5 * (T["visit_to_booking"] - ab / av) * av
realloc = 0.10 * av * (T["visit_to_booking"] - ab / av)  # conservative: reallocated leads convert at network avg, not E/C rate
out["a3"] = dict(A_cps=len(A), A_visits=av, A_bookings=ab, A_rate=round(ab / av, 4), EC_cps=len(EC), EC_visits=ecv, EC_bookings=ecb, EC_rate=round(ecb / ecv, 4),
                 zero_book_large=[c["cp_id"] for c in A if c["bookings"] == 0], zero_book_large_visits=sum(c["scheduled"] for c in A if c["bookings"] == 0),
                 extra_bookings_training=round(gap_half, 1), extra_bookings_realloc=round(realloc, 1))
# 4. Token / booking quality: low-token resolved bookings forfeit at the >=1L rate
t = {x["test"]: x for x in R["analyses"]["significance_tests"]}["Token < Rs 1 lakh vs >= Rs 1 lakh (resolved bookings)"]
n_lo = int(t["group1"].split("/")[1]); f_lo = int(t["group1"].split("/")[0])
saved = f_lo - n_lo * t["rate2"]
out["a4"] = dict(low_token_resolved=n_lo, low_token_forfeits=f_lo, low_rate=t["rate1"], high_rate=t["rate2"], forfeits_avoided=round(saved, 1),
                 new_forfeit_rate=round((T["forfeited"] - saved) / (T["registered"] + T["forfeited"]), 4),
                 forfeited_value_lakh=round(sum(r["offer_price_lakh"] for r in V if r["is_forfeited"]), 1))
# 5. Registration tracking + RM coaching: RM-01 and RM-07 reach their CP-mix expected bookings
cprate = {c["cp_id"]: c["visit_to_booking"] for c in R["cp"] if c["scheduled"]}
exp = {}; obs = {}
for r in V:
    exp[r["rm"]] = exp.get(r["rm"], 0) + cprate[r["cp_id"]]; obs[r["rm"]] = obs.get(r["rm"], 0) + r["is_booked"]
out["a5"] = dict(oe={k: round(obs[k] / exp[k], 2) for k in sorted(exp)}, expected={k: round(exp[k], 1) for k in sorted(exp)}, observed=obs,
                 rm_gap_bookings=round(exp["RM-01"] - obs["RM-01"] + exp["RM-07"] - obs["RM-07"], 1),
                 pending=T["pending"], pending_over45=next(d["records"] for d in R["dq"] if d["column"] == "booking_status"),
                 pending_value_lakh=round(sum(r["offer_price_lakh"] for r in V if r["is_pending"]), 1))
json.dump(out, open(os.path.join(HERE, "impact.json"), "w"), indent=1)
print(json.dumps(out, indent=1))

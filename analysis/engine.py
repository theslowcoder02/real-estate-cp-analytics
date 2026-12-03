"""
CRM analysis engine - Data Analyst Intern Assessment (resale brokerage, Delhi NCR)

Reproducible pipeline: source_data.xlsx -> cleaned visits + metrics (results.json)
Runs on standard library + openpyxl only (pandas unavailable in this environment).

Unit of analysis: one Visits row (visit_id) = one buyer-property opportunity scheduled by a CP.
There is no buyer_id, so unique buyers cannot be identified; all rates are per opportunity.
"""
import json, statistics as st, collections as C, datetime as dt, math, os, sys
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "source_data.xlsx")

# ----------------------------------------------------------------- load
def load(ws):
    it = ws.iter_rows(values_only=True)
    h = list(next(it)); out = []
    for r in it:
        if all(v is None for v in r):
            continue
        out.append({k: v for k, v in zip(h, r) if k})
    return out

wb = openpyxl.load_workbook(SRC)
RAW_V = load(wb["Visits"]); CPM = load(wb["CP_Master"]); PRM = load(wb["Properties"])
cp_by = {r["cp_id"]: r for r in CPM}
pr_by = {r["property_id"]: r for r in PRM}

# ----------------------------------------------------------------- clean
dq = []  # data quality log
def log(issue, col, n, impact, fix, treat):
    dq.append(dict(issue=issue, column=col, records=n, impact=impact, recommendation=fix, treatment=treat))

seen = {}; V = []; dup_rows = 0; dup_bookings = 0
for r in RAW_V:
    key = r["visit_id"]
    if key in seen:
        if seen[key] == r:
            dup_rows += 1
            if r["booking_date"]: dup_bookings += 1
            continue
    seen[key] = r
    V.append(dict(r))
log("Exact duplicate visit rows (same visit_id, every field identical)", "visit_id (all columns)", dup_rows,
    f"Inflates visits by {dup_rows}; {dup_bookings} duplicates are bookings, so booking counts would be overstated by {dup_bookings}",
    "Enforce visit_id as a unique primary key; block re-import of the same record",
    "Kept first occurrence, removed copy (flag retained in DQ log)")

# near-duplicates: same CP + property + scheduled date but different visit_id
grp = C.defaultdict(list)
for r in V: grp[(r["cp_id"], r["property_id"], r["visit_scheduled_on"])].append(r)
near = [g for g in grp.values() if len(g) > 1]
for g in near:
    for r in g: r["flag_possible_duplicate"] = True
log("Possible duplicate visits: same CP, property and visit date under different visit_ids", "cp_id + property_id + visit_scheduled_on",
    sum(len(g) for g in near), "May double-count a single buyer visit", "Add buyer_id / phone hash and a duplicate check at scheduling",
    "Retained (cannot prove duplication without buyer ID); flagged")

# locality casing
upper = sum(1 for r in V if r["locality"] != r["locality"].strip().title() and r["locality"].isupper())
canon = {p["locality"].lower(): p["locality"] for p in PRM}
for r in V:
    r["locality_raw"] = r["locality"]
    r["locality"] = canon.get(r["locality"].strip().lower(), r["locality"].strip())
log("Locality entered in inconsistent case (e.g. 'GOLF COURSE EXT' vs 'Golf Course Ext')", "locality", upper,
    "Splits 11 real localities into 22 labels; locality reports under-count volume", "Replace free text with a dropdown sourced from the Properties master (or derive from property_id)",
    "Mapped to canonical spelling from Properties master; all rows match property locality")

# RM missing
rm_blank = sum(1 for r in V if not r["rm"])
for r in V: r["rm"] = r["rm"] or "Unassigned"
log("Relationship Manager not assigned", "rm", rm_blank,
    "Visits with no owner: no accountability for follow-up, RM performance understated", "Make RM mandatory at scheduling; auto-assign by locality roster",
    "Labelled 'Unassigned' and reported as a separate group (not imputed)")

done = [r for r in V if r["visit_status"] == "Done"]
fb_blank_done = sum(1 for r in done if r["feedback"] is None)
log("Feedback missing for completed visits", "feedback", fb_blank_done,
    f"{fb_blank_done/len(done):.0%} of completed visits have no buyer feedback; objection analysis and follow-up impossible for them",
    "Make feedback mandatory before a Done visit can be closed; add structured objection fields",
    "Kept as 'Not captured' category; never treated as negative feedback")
nondone = [r for r in V if r["visit_status"] != "Done"]
log("No reason recorded for No-show / Cancelled / Gate rejected visits", "(field missing)", len(nondone),
    "Cannot tell whether drop-off is buyer intent, CP qualification, or access/gate issue", "Add mandatory 'non-completion reason' picklist",
    "Analysed by CP, locality, lead time only")
offer_nobook = sum(1 for r in V if r["offer_price_lakh"] is not None and not r["booking_date"])
log("Offers with no recorded outcome (no booking, no lost reason, no offer date)", "offer_price_lakh", offer_nobook,
    "Lost negotiations are invisible; no offer date means offer-stage speed cannot be measured", "Add offer_date, offer_status (Accepted/Countered/Rejected) and lost_reason",
    "Counted as open/lost offers")
pend = [r for r in V if r["booking_status"] == "Agreement pending"]
DATA_END = max(r["visit_scheduled_on"] for r in V)
EXTRACT = max(max(r["booking_date"] for r in V if r["booking_date"]), max(r["registry_date"] for r in V if r["registry_date"]))
stale = [r for r in pend if (EXTRACT - r["booking_date"]).days > 45]
log("Bookings stuck in 'Agreement pending' beyond 45 days (longest registered booking took 74 days)", "booking_status", len(stale),
    "Ageing bookings carry high forfeiture risk and are not escalated", "Add agreement_date + ageing alert at 21/35/45 days",
    "Excluded from registration/forfeiture rates (outcome unresolved); reported separately")
log("No forfeiture reason or refund/forfeit amount captured", "(field missing)", sum(1 for r in V if r["booking_status"] == "Forfeited"),
    "Cannot separate loan rejection, legal/title issue or buyer remorse", "Add forfeiture_reason picklist and forfeited_amount",
    "Analysed against token size, days to book, feedback and CP")
log("No buyer identifier (name/phone hash)", "(field missing)", len(V),
    "Unique buyers, repeat buyers and cross-CP lead duplication cannot be measured", "Add buyer_id (hashed phone) at lead creation",
    "All metrics computed per visit opportunity, stated in definitions")
log("Revisit stored only as a count (no revisit dates/outcomes)", "revisit_count", sum(1 for r in V if r["revisit_count"]),
    "Cannot measure time between visits or who drove the revisit", "Log each revisit as its own activity with date",
    "Used revisit_count >= 1 as revisit flag")
cp_names = C.Counter(c["cp_name"] for c in CPM)
log("Same CP name used by multiple CP IDs (e.g. 'Sai Homes' x8)", "CP_Master.cp_name", sum(v for v in cp_names.values() if v > 1),
    "Possible duplicate partner records or ambiguous naming; risk of split commissions/credit", "Add RERA number / PAN as unique partner key and verify",
    "Retained: CP ID treated as the partner key; flagged for verification")
inactive = [c for c in CPM if c["cp_id"] not in {r["cp_id"] for r in V}]
log("Onboarded CPs with zero visits in the 6-month window", "CP_Master.cp_id", len(inactive),
    "Partner base overstated; onboarding spend not producing activity", "Track first_visit_date and activation status in CP master",
    "Classified as Dormant (never activated)")
log("Blank trailing columns in CP_Master / Properties export", "sheet structure", 2,
    "Cosmetic; can break imports into BI tools", "Clean export template", "Ignored")
log("Numeric counters stored as decimals (revisit_count, team_size, experience_yrs = 1.0)", "revisit_count, team_size, experience_yrs", len(V),
    "Cosmetic; can mislead type inference", "Set integer field types", "Cast to integer")

# ----------------------------------------------------------------- derived fields
for r in V:
    r["revisit_count"] = int(r["revisit_count"])
    r["month"] = r["visit_scheduled_on"].strftime("%Y-%m")
    r["is_done"] = r["visit_status"] == "Done"
    r["is_revisit"] = r["revisit_count"] >= 1
    r["is_offer"] = r["offer_price_lakh"] is not None
    r["is_booked"] = r["booking_date"] is not None
    r["is_registered"] = r["booking_status"] == "Registered"
    r["is_forfeited"] = r["booking_status"] == "Forfeited"
    r["is_pending"] = r["booking_status"] == "Agreement pending"
    r["lead_to_visit_days"] = (r["visit_scheduled_on"] - r["lead_created_on"]).days
    r["days_to_book"] = (r["booking_date"] - r["visit_scheduled_on"]).days if r["is_booked"] else None
    r["days_book_to_reg"] = (r["registry_date"] - r["booking_date"]).days if r["is_registered"] else None
    r["days_visit_to_reg"] = (r["registry_date"] - r["visit_scheduled_on"]).days if r["is_registered"] else None
    p = pr_by[r["property_id"]]
    r["listed_price_lakh"] = p["listed_price_lakh"]; r["config"] = p["config"]; r["city"] = p["city"]
    r["budget_fit"] = round(r["buyer_budget_lakh"] / p["listed_price_lakh"], 3)
    r["token_pct_offer"] = round(r["token_amount"] / (r["offer_price_lakh"] * 1e5) * 100, 2) if r["is_booked"] else None
    c = cp_by[r["cp_id"]]
    r["cp_type"] = c["cp_type"]; r["cp_app_user"] = c["app_user"]
    r["feedback_clean"] = r["feedback"] if r["feedback"] else ("Not captured" if r["is_done"] else "N/A (not done)")
    r.setdefault("flag_possible_duplicate", False)

# ----------------------------------------------------------------- helpers
def rate(a, b): return round(a / b, 4) if b else None
def med(x): return round(st.median(x), 1) if x else None
def avg(x): return round(st.mean(x), 1) if x else None

def summarize(rows):
    n = len(rows); d = [r for r in rows if r["is_done"]]
    b = [r for r in rows if r["is_booked"]]
    R = sum(r["is_registered"] for r in rows); F = sum(r["is_forfeited"] for r in rows); P = sum(r["is_pending"] for r in rows)
    return dict(
        scheduled=n, done=len(d), no_show=sum(r["visit_status"] == "No-show" for r in rows),
        gate_rejected=sum(r["visit_status"] == "Gate rejected" for r in rows),
        cancelled=sum(r["visit_status"] == "Cancelled" for r in rows),
        revisit=sum(r["is_revisit"] for r in rows), revisit_events=sum(r["revisit_count"] for r in rows),
        offers=sum(r["is_offer"] for r in rows), bookings=len(b), registered=R, forfeited=F, pending=P,
        completion_rate=rate(len(d), n), no_show_rate=rate(sum(r["visit_status"] == "No-show" for r in rows), n),
        revisit_rate=rate(sum(r["is_revisit"] for r in rows), len(d)),
        offer_rate=rate(sum(r["is_offer"] for r in rows), len(d)),
        visit_to_booking=rate(len(b), n), done_to_booking=rate(len(b), len(d)),
        visit_to_registration=rate(R, n),
        reg_rate_resolved=rate(R, R + F), forfeit_rate_resolved=rate(F, R + F),
        forfeit_rate_all=rate(F, len(b)),
        feedback_capture=rate(sum(1 for r in d if r["feedback"]), len(d)),
        liked_share=rate(sum(1 for r in d if r["feedback"] == "Liked"), sum(1 for r in d if r["feedback"])),
        avg_token=avg([r["token_amount"] for r in b]), median_token=med([r["token_amount"] for r in b]),
        avg_days_to_book=avg([r["days_to_book"] for r in b]), median_days_to_book=med([r["days_to_book"] for r in b]),
        avg_days_book_to_reg=avg([r["days_book_to_reg"] for r in rows if r["is_registered"]]),
        avg_days_visit_to_reg=avg([r["days_visit_to_reg"] for r in rows if r["is_registered"]]),
        booked_value_lakh=round(sum(r["offer_price_lakh"] for r in b), 1),
        registered_value_lakh=round(sum(r["offer_price_lakh"] for r in rows if r["is_registered"]), 1),
    )

TOT = summarize(V)
P_BOOK = TOT["visit_to_booking"]; P_REG = TOT["visit_to_registration"]
K = 20  # shrinkage strength (pseudo-visits) for small-sample adjustment

# ----------------------------------------------------------------- CP profile
cpv = C.defaultdict(list)
for r in V: cpv[r["cp_id"]].append(r)
CP = []
for c in CPM:
    rows = cpv.get(c["cp_id"], [])
    s = summarize(rows)
    s.update(cp_id=c["cp_id"], cp_name=c["cp_name"], cp_type=c["cp_type"], city=c["city"], home_locality=c["home_locality"],
             team_size=int(c["team_size"]), experience_yrs=int(c["experience_yrs"]), app_user=c["app_user"],
             onboarded_on=c["onboarded_on"].date().isoformat())
    if rows:
        last = max(r["visit_scheduled_on"] for r in rows); first = min(r["visit_scheduled_on"] for r in rows)
        s["first_visit"] = first.date().isoformat(); s["last_visit"] = last.date().isoformat()
        s["days_since_last_visit"] = (DATA_END - last).days
        s["active_months"] = len({r["month"] for r in rows})
        late = sum(1 for r in rows if r["visit_scheduled_on"] > DATA_END - dt.timedelta(days=60))
        s["visits_last_60d"] = late
        s["top_locality"] = C.Counter(r["locality"] for r in rows).most_common(1)[0][0]
    else:
        s.update(first_visit=None, last_visit=None, days_since_last_visit=None, active_months=0, visits_last_60d=0, top_locality=None)
    # empirical-Bayes smoothed rates (shrink small samples toward the network average)
    s["adj_booking_rate"] = round((s["bookings"] + K * P_BOOK) / (s["scheduled"] + K), 4)
    s["adj_reg_rate"] = round((s["registered"] + K * P_REG) / (s["scheduled"] + K), 4)
    CP.append(s)

active = [c for c in CP if c["scheduled"] > 0]
vols = sorted(c["scheduled"] for c in active)
def pct(arr, q):
    arr = sorted(arr); i = (len(arr) - 1) * q; lo = math.floor(i); hi = math.ceil(i)
    return arr[lo] + (arr[hi] - arr[lo]) * (i - lo)
TH = dict(vol_p25=pct(vols, .25), vol_p50=pct(vols, .5), vol_p75=pct(vols, .75), vol_p90=pct(vols, .9))
bdays = [r["days_to_book"] for r in V if r["is_booked"]]
TH["days_to_book_p25"] = pct(bdays, .25); TH["days_to_book_median"] = pct(bdays, .5)
TH["network_booking_rate"] = P_BOOK; TH["network_reg_rate"] = P_REG
TH["network_forfeit_rate"] = TOT["forfeit_rate_resolved"]
TH["dormant_days"] = 45
TH["adj_rate_p75"] = pct([c["adj_booking_rate"] for c in active], .75)

# volume tiers: CP visit counts are bimodal (1-15 visits vs 25-81 visits, nothing in between) -> natural break at 25
TH["large_cp_min_visits"] = 25
TH["hidden_adj_rate_min"] = round(1.25 * P_BOOK, 4)
TH["fast_close_median_days_max"] = 5
TH["high_perf_rate_min"] = round(1.5 * P_BOOK, 4)
for c in CP:
    n = c["scheduled"]
    c["volume_tier"] = "Inactive (0)" if n == 0 else ("Large (25+)" if n >= 25 else ("Mid (10-24)" if n >= 10 else "Small (1-9)"))
    c["expected_registrations"] = round(c["registered"] + c["pending"] * TOT["reg_rate_resolved"], 2)
    c["adj_forfeit_rate"] = round((c["forfeited"] + 2 * TOT["forfeit_rate_resolved"]) / (c["registered"] + c["forfeited"] + 2), 4)

# priority score (0-100): percentile ranks among active CPs
def prank(vals, v):
    return sum(1 for x in vals if x < v) / len(vals) + 0.5 * sum(1 for x in vals if x == v) / len(vals)
A_ = [c for c in CP if c["scheduled"]]
cols = {k: [c[k] for c in A_] for k in ("adj_booking_rate", "expected_registrations", "scheduled", "adj_forfeit_rate")}
for c in CP:
    if not c["scheduled"]:
        c["priority_score"] = 0; continue
    c["priority_score"] = round(100 * (0.40 * prank(cols["adj_booking_rate"], c["adj_booking_rate"])
                                      + 0.30 * prank(cols["expected_registrations"], c["expected_registrations"])
                                      + 0.15 * prank(cols["scheduled"], c["scheduled"])
                                      + 0.15 * (1 - prank(cols["adj_forfeit_rate"], c["adj_forfeit_rate"]))), 1)
rank = sorted([c for c in CP if c["scheduled"]], key=lambda c: (-c["priority_score"], -c["registered"]))
for i, c in enumerate(rank, 1): c["rank"] = i
for c in CP: c.setdefault("rank", None)

def segs(c):
    out = []
    if c["scheduled"] == 0:
        return ["D. Dormant - never activated"]
    lapsed = c["days_since_last_visit"] > TH["dormant_days"]
    if lapsed: out.append("D. Dormant - lapsed")
    big = c["scheduled"] >= TH["large_cp_min_visits"]
    frf = c["forfeit_rate_resolved"]
    if big and c["visit_to_booking"] < P_BOOK:
        out.append("A. High volume, low conversion")
    if big and c["visit_to_booking"] >= TH["high_perf_rate_min"] and (frf is None or frf <= TOT["forfeit_rate_resolved"]) and not lapsed:
        out.append("E. Consistent high performer")
    if c["bookings"] >= 2 and c["median_days_to_book"] <= TH["fast_close_median_days_max"]:
        out.append("B. Fast closer")
    if not big and c["bookings"] >= 2 and c["adj_booking_rate"] >= TH["hidden_adj_rate_min"] and c["forfeited"] < c["bookings"] / 2:
        out.append("C. Hidden high potential")
    if c["bookings"] >= 3 and frf is not None and frf >= 0.5:
        out.append("F. Converts but forfeits")
    return out or ["Core / monitor"]
order = ["E. Consistent high performer", "C. Hidden high potential", "B. Fast closer", "F. Converts but forfeits",
         "A. High volume, low conversion", "D. Dormant - lapsed", "D. Dormant - never activated", "Core / monitor"]
for c in CP:
    s = segs(c); c["segments"] = s
    c["primary_segment"] = sorted(s, key=order.index)[0]

def action(c):
    p = c["primary_segment"]
    if p == "D. Dormant - never activated": return "Reactivation: activation call, onboarding refresh, first-visit incentive"
    if p == "E. Consistent high performer": return "More inventory exposure + priority lead allocation; RM relationship"
    if p == "C. Hidden high potential": return "Better lead allocation: give more qualified leads, review after 60 days"
    if p == "B. Fast closer": return "Relationship management; share fresh inventory first; verify token/loan on fast deals"
    if p == "F. Converts but forfeits": return "Booking-quality review: loan pre-approval and min. token before booking"
    if p == "A. High volume, low conversion":
        if c["bookings"] == 0: return "Reduced prioritisation + sales training until first bookings; enforce pre-qualification"
        if (c["no_show_rate"] or 0) > TOT["no_show_rate"]: return "Sales training: buyer pre-qualification + visit confirmation (no-show control)"
        return "Sales training: objection handling, offer push after revisit"
    if p == "D. Dormant - lapsed": return "Reactivation campaign: RM call + targeted inventory"
    if c["scheduled"] >= 10 and c["bookings"] == 0: return "Sales training + monitor"
    return "Monitor (standard allocation)"
for c in CP: c["recommended_action"] = action(c)

# ----------------------------------------------------------------- funnel
F = TOT
funnel = [
    ("Scheduled", F["scheduled"]), ("Done", F["done"]), ("Revisit", F["revisit"]),
    ("Offer", F["offers"]), ("Booked", F["bookings"]), ("Registered", F["registered"]),
]
funnel_rows = []
for i, (k, v) in enumerate(funnel):
    prev = funnel[i - 1][1] if i else None
    funnel_rows.append(dict(stage=k, count=v, pct_of_scheduled=rate(v, F["scheduled"]),
                            stage_conversion=rate(v, prev) if prev else 1.0, drop=(prev - v) if prev else 0))

# revisit vs conversion (revisit is not a gate: some book without revisit)
def grp_rate(rows, keyf, labels=None):
    g = C.defaultdict(list)
    for r in rows: g[keyf(r)].append(r)
    out = []
    for k, rs in sorted(g.items(), key=lambda kv: str(kv[0])):
        s = summarize(rs); s["group"] = k; out.append(s)
    return out

analyses = {}
analyses["revisit_vs_conversion"] = grp_rate(done, lambda r: min(r["revisit_count"], 3))
analyses["feedback_vs_conversion"] = grp_rate(done, lambda r: r["feedback_clean"])
analyses["lead_time_vs_status"] = grp_rate(V, lambda r: "0 same day" if r["lead_to_visit_days"] == 0 else ("1-2 days" if r["lead_to_visit_days"] <= 2 else ("3-5 days" if r["lead_to_visit_days"] <= 5 else "6-7 days")))
analyses["budget_fit_vs_conversion"] = grp_rate(V, lambda r: "<0.90 (budget below listing)" if r["budget_fit"] < 0.9 else ("0.90-1.00" if r["budget_fit"] < 1.0 else ">=1.00 (budget covers listing)"))
analyses["month"] = grp_rate(V, lambda r: r["month"])
analyses["cp_type"] = grp_rate(V, lambda r: r["cp_type"])
analyses["app_user"] = grp_rate(V, lambda r: r["cp_app_user"])
analyses["config"] = grp_rate(V, lambda r: r["config"])
analyses["city"] = grp_rate(V, lambda r: r["city"])
booked = [r for r in V if r["is_booked"]]
analyses["token_vs_outcome"] = grp_rate(booked, lambda r: int(r["token_amount"]))
analyses["token_pct_vs_outcome"] = grp_rate(booked, lambda r: "<0.5% of price" if r["token_pct_offer"] < 0.5 else ("0.5-1%" if r["token_pct_offer"] < 1 else (">=1%")))
analyses["days_to_book_vs_outcome"] = grp_rate(booked, lambda r: "a) 1-3 days" if r["days_to_book"] <= 3 else ("b) 4-10 days" if r["days_to_book"] <= 10 else ("c) 11-30 days" if r["days_to_book"] <= 30 else "d) 31+ days")))
analyses["feedback_vs_outcome_booked"] = grp_rate(booked, lambda r: r["feedback_clean"])
analyses["revisit_vs_outcome_booked"] = grp_rate(booked, lambda r: "Revisited" if r["is_revisit"] else "No revisit")
analyses["status_mix"] = C.Counter(r["visit_status"] for r in V)
analyses["feedback_mix_done"] = C.Counter(r["feedback_clean"] for r in done)
LOC = grp_rate(V, lambda r: r["locality"])
for l in LOC:
    l["city"] = next(p["city"] for p in PRM if p["locality"] == l["group"])
    l["avg_listed_price"] = round(st.mean(r["listed_price_lakh"] for r in V if r["locality"] == l["group"]), 1)
    l["adj_booking_rate"] = round((l["bookings"] + K * P_BOOK) / (l["scheduled"] + K), 4)
RM = grp_rate(V, lambda r: r["rm"])
for x in RM: x["adj_booking_rate"] = round((x["bookings"] + K * P_BOOK) / (x["scheduled"] + K), 4)
RM_LOC = {}
for r in V: RM_LOC.setdefault(r["rm"], C.Counter())[r["locality"]] += 1

# CP no-show vs conversion (CPs with >= 10 visits)
big = [c for c in active if c["scheduled"] >= 10]
def corr(x, y):
    mx, my = st.mean(x), st.mean(y)
    sx = math.sqrt(sum((a - mx) ** 2 for a in x)); sy = math.sqrt(sum((b - my) ** 2 for b in y))
    return round(sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sx * sy), 3)
analyses["corr_cp_noshow_vs_done_to_booking"] = corr([c["no_show_rate"] for c in big], [c["done_to_booking"] for c in big])
analyses["corr_cp_volume_vs_booking_rate"] = corr([c["scheduled"] for c in big], [c["visit_to_booking"] for c in big])
analyses["corr_cp_feedback_capture_vs_booking"] = corr([c["feedback_capture"] for c in big], [c["done_to_booking"] for c in big])
analyses["corr_cp_revisit_rate_vs_booking"] = corr([c["revisit_rate"] for c in big], [c["done_to_booking"] for c in big])
analyses["n_cps_for_corr"] = len(big)

# concentration
reg_sorted = sorted(active, key=lambda c: -c["registered"])
tot_reg = TOT["registered"]; cum = 0; top_share = {}
for i, c in enumerate(reg_sorted, 1):
    cum += c["registered"]
    if i in (10, 20, 30): top_share[i] = round(cum / tot_reg, 3)
analyses["registration_concentration_topN"] = top_share
analyses["cps_with_zero_bookings"] = sum(1 for c in active if c["bookings"] == 0)
analyses["cps_with_registration"] = sum(1 for c in active if c["registered"] > 0)

analyses["volume_tier"] = []
for t in ["Large (25+)", "Mid (10-24)", "Small (1-9)"]:
    ids = {c["cp_id"] for c in CP if c["volume_tier"] == t}
    x = summarize([r for r in V if r["cp_id"] in ids]); x["group"] = t; x["cps"] = len(ids); analyses["volume_tier"].append(x)

# ----------------------------------------------------------------- significance tests (two-proportion z-test)
def ztest(name, x1, n1, x2, n2, metric):
    p1, p2 = x1 / n1, x2 / n2; p = (x1 + x2) / (n1 + n2)
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2)); z = (p1 - p2) / se if se else 0
    pv = math.erfc(abs(z) / math.sqrt(2))
    return dict(test=name, metric=metric, group1=f"{x1}/{n1}", rate1=round(p1, 4), group2=f"{x2}/{n2}", rate2=round(p2, 4),
                z=round(z, 2), p_value=round(pv, 4), significant_5pct=pv < 0.05)
def cnt(rows, f): return sum(1 for r in rows if f(r))
T = []
fb_y = [r for r in done if r["feedback"]]; fb_n = [r for r in done if not r["feedback"]]
T.append(ztest("Feedback captured vs not captured (done visits)", cnt(fb_y, lambda r: r["is_booked"]), len(fb_y), cnt(fb_n, lambda r: r["is_booked"]), len(fb_n), "booking rate"))
rv = [r for r in done if r["is_revisit"]]; nrv = [r for r in done if not r["is_revisit"]]
T.append(ztest("Revisited vs single visit (done visits)", cnt(rv, lambda r: r["is_booked"]), len(rv), cnt(nrv, lambda r: r["is_booked"]), len(nrv), "booking rate"))
lt0 = [r for r in V if r["lead_to_visit_days"] == 0]; lt6 = [r for r in V if r["lead_to_visit_days"] >= 6]
T.append(ztest("Visit scheduled 6-7 days after lead vs same day", cnt(lt6, lambda r: r["visit_status"] == "No-show"), len(lt6), cnt(lt0, lambda r: r["visit_status"] == "No-show"), len(lt0), "no-show rate"))
bf1 = [r for r in V if r["budget_fit"] >= 1]; bf0 = [r for r in V if r["budget_fit"] < 0.9]
T.append(ztest("Budget >= listing vs budget < 90% of listing", cnt(bf1, lambda r: r["is_booked"]), len(bf1), cnt(bf0, lambda r: r["is_booked"]), len(bf0), "booking rate"))
res = [r for r in V if r["is_registered"] or r["is_forfeited"]]
lo = [r for r in res if r["token_amount"] < 100000]; hi = [r for r in res if r["token_amount"] >= 100000]
T.append(ztest("Token < Rs 1 lakh vs >= Rs 1 lakh (resolved bookings)", cnt(lo, lambda r: r["is_forfeited"]), len(lo), cnt(hi, lambda r: r["is_forfeited"]), len(hi), "forfeiture rate"))
mid = [r for r in res if 11 <= r["days_to_book"] <= 30]; oth = [r for r in res if not (11 <= r["days_to_book"] <= 30)]
T.append(ztest("Booked 11-30 days after visit vs other timings (resolved)", cnt(mid, lambda r: r["is_forfeited"]), len(mid), cnt(oth, lambda r: r["is_forfeited"]), len(oth), "forfeiture rate"))
large = {c["cp_id"] for c in CP if c["volume_tier"] == "Large (25+)"}
L_ = [r for r in V if r["cp_id"] in large]; S_ = [r for r in V if r["cp_id"] not in large]
T.append(ztest("Large CPs (25+ visits) vs all other active CPs", cnt(L_, lambda r: r["is_booked"]), len(L_), cnt(S_, lambda r: r["is_booked"]), len(S_), "booking rate"))
T.append(ztest("Large CPs vs all other active CPs", cnt(L_, lambda r: r["visit_status"] == "No-show"), len(L_), cnt(S_, lambda r: r["visit_status"] == "No-show"), len(S_), "no-show rate"))
w = [r for r in V if r["rm"] in ("RM-01", "RM-07")]; o = [r for r in V if r["rm"] not in ("RM-01", "RM-07", "Unassigned")]
T.append(ztest("RM-01 + RM-07 vs other named RMs", cnt(w, lambda r: r["is_booked"]), len(w), cnt(o, lambda r: r["is_booked"]), len(o), "booking rate"))
cn = [r for r in V if r["locality"] == "Central Noida"]; oc = [r for r in V if r["locality"] != "Central Noida"]
T.append(ztest("Central Noida vs all other localities", cnt(cn, lambda r: r["is_booked"]), len(cn), cnt(oc, lambda r: r["is_booked"]), len(oc), "booking rate"))
th_ = [r for r in res if r["feedback"] == "Thinking"]; ot_ = [r for r in res if r["feedback"] != "Thinking"]
T.append(ztest("Booked after 'Thinking' feedback vs other feedback (resolved)", cnt(th_, lambda r: r["is_forfeited"]), len(th_), cnt(ot_, lambda r: r["is_forfeited"]), len(ot_), "forfeiture rate"))
analyses["significance_tests"] = T

seg_counts = C.Counter(c["primary_segment"] for c in CP)
seg_any = C.Counter(s for c in CP for s in c["segments"])

def ser(o):
    if isinstance(o, (dt.datetime, dt.date)): return o.isoformat()[:10]
    raise TypeError(type(o))

out = dict(meta=dict(raw_visits=len(RAW_V), clean_visits=len(V), cps=len(CPM), properties=len(PRM), active_cps=len(active),
                     data_start=min(r["visit_scheduled_on"] for r in V), data_end=DATA_END, extract_date=EXTRACT, shrinkage_k=K),
           totals=TOT, thresholds=TH, funnel=funnel_rows, analyses=analyses, locality=LOC, rm=RM,
           rm_locality={k: dict(v) for k, v in RM_LOC.items()}, cp=CP, segment_primary=seg_counts, segment_any=seg_any, dq=dq)
with open(os.path.join(HERE, "results.json"), "w") as f: json.dump(out, f, default=ser, indent=1)
with open(os.path.join(HERE, "visits_clean.json"), "w") as f: json.dump(V, f, default=ser)
print("ok", len(V), "visits;", len(active), "active CPs")

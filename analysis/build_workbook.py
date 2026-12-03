"""Builds outputs/CRM_Analysis_Workbook.xlsx (Excel / Google Sheets compatible).
Dashboard sheet is formula-driven (COUNTIFS on Visits_Clean) with dropdown filters, so it stays live after upload to Google Sheets."""
import json, os, datetime as dt
import xlsxwriter
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "outputs", "CRM_Analysis_Workbook.xlsx")
R = json.load(open(os.path.join(HERE, "results.json")))
V = json.load(open(os.path.join(HERE, "visits_clean.json")))
T = R["totals"]

wb = xlsxwriter.Workbook(OUT)
NAVY = "#13294B"; BLUE = "#257DE0"; ORANGE = "#F47230"; GREY = "#5F6368"
f = lambda **k: wb.add_format({"font_name": "Calibri", "font_size": 10, **k})
H1 = f(bold=True, font_size=16, font_color=NAVY); H2 = f(bold=True, font_size=12, font_color=NAVY)
NOTE = f(italic=True, font_color=GREY, text_wrap=False); TXT = f(); WRAP = f(text_wrap=True, valign="top")
HDR = f(bold=True, font_color="white", bg_color=NAVY, border=1, border_color="#D0D4DA", text_wrap=True, valign="vcenter")
CELL = f(border=1, border_color="#E3E5E9"); NUM = f(border=1, border_color="#E3E5E9", num_format="#,##0")
DEC = f(border=1, border_color="#E3E5E9", num_format="0.0"); PCT = f(border=1, border_color="#E3E5E9", num_format="0.0%")
RUPEE = f(border=1, border_color="#E3E5E9", num_format="[$₹-4009]#,##0"); DATE = f(border=1, border_color="#E3E5E9", num_format="dd-mmm-yyyy")
CWRAP = f(border=1, border_color="#E3E5E9", text_wrap=True, valign="top")
KL = f(bold=True, font_color=GREY, font_size=9, bg_color="#F5F6F8", border=1, border_color="#E3E5E9")
KV = f(bold=True, font_size=18, font_color=NAVY, bg_color="#F5F6F8", border=1, border_color="#E3E5E9", num_format="#,##0")
KVP = f(bold=True, font_size=18, font_color=NAVY, bg_color="#F5F6F8", border=1, border_color="#E3E5E9", num_format="0.0%")
KVD = f(bold=True, font_size=18, font_color=NAVY, bg_color="#F5F6F8", border=1, border_color="#E3E5E9", num_format="0.0")
SEL = f(bold=True, bg_color="#FFF4CC", border=2, border_color=BLUE, font_size=11)

def table(ws, r0, c0, headers, rows, fmts, widths=None, name=None):
    ws.write_row(r0, c0, headers, HDR)
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            fm = fmts[j] if j < len(fmts) else CELL
            if v is None: ws.write_blank(r0 + 1 + i, c0 + j, None, fm)
            else: ws.write(r0 + 1 + i, c0 + j, v, fm)
    if widths:
        for j, w in enumerate(widths): ws.set_column(c0 + j, c0 + j, w)
    return r0 + 1 + len(rows)

def d(s): return dt.datetime.strptime(s[:10], "%Y-%m-%d") if s else None

# ------------------------------------------------------------------ Visits_Clean (data sheet, referenced by dashboard)
vs = wb.add_worksheet("Visits_Clean")
cols = [("visit_id", CELL, 9), ("lead_created_on", DATE, 12), ("visit_scheduled_on", DATE, 12), ("month", CELL, 8), ("cp_id", CELL, 8),
        ("cp_type", CELL, 10), ("property_id", CELL, 9), ("locality", CELL, 18), ("locality_raw", CELL, 18), ("city", CELL, 10),
        ("config", CELL, 8), ("rm", CELL, 10), ("buyer_budget_lakh", DEC, 9), ("listed_price_lakh", DEC, 9), ("budget_fit", f(border=1, border_color="#E3E5E9", num_format="0.00"), 8),
        ("visit_status", CELL, 12), ("revisit_count", NUM, 7), ("is_done", NUM, 6), ("is_revisit", NUM, 6), ("feedback_clean", CELL, 14),
        ("offer_price_lakh", DEC, 9), ("is_offer", NUM, 6), ("booking_date", DATE, 12), ("token_amount", RUPEE, 10), ("token_pct_offer", DEC, 8),
        ("booking_status", CELL, 15), ("registry_date", DATE, 12), ("is_booked", NUM, 6), ("is_registered", NUM, 6), ("is_forfeited", NUM, 6),
        ("is_pending", NUM, 6), ("lead_to_visit_days", NUM, 7), ("days_to_book", NUM, 7), ("days_book_to_reg", NUM, 7), ("flag_possible_duplicate", NUM, 7)]
vs.write_row(0, 0, [c[0] for c in cols], HDR); vs.set_row(0, 30)
for j, c in enumerate(cols): vs.set_column(j, j, c[2])
for i, r in enumerate(V, 1):
    for j, (k, fm, _) in enumerate(cols):
        v = r.get(k)
        if k == "month": v = int(r["month"].replace("-", ""))
        elif k in ("lead_created_on", "visit_scheduled_on", "booking_date", "registry_date"): v = d(v)
        elif isinstance(v, bool): v = int(v)
        if v is None: vs.write_blank(i, j, None, fm)
        elif isinstance(v, dt.datetime): vs.write_datetime(i, j, v, fm)
        else: vs.write(i, j, v, fm)
N = len(V) + 1
vs.autofilter(0, 0, N - 1, len(cols) - 1); vs.freeze_panes(1, 1)
col = {c[0]: xlsxwriter.utility.xl_col_to_name(j) for j, c in enumerate(cols)}
def rng(k): return f"Visits_Clean!${col[k]}$2:${col[k]}${N}"

# ------------------------------------------------------------------ Dashboard (formula-driven)
db = wb.add_worksheet("Dashboard"); db.hide_gridlines(2); db.set_zoom(90)
db.set_column("A:A", 2); db.set_column("B:M", 13)
db.write("B1", "Channel Partner & CRM Funnel Dashboard", H1)
db.write("B2", "Resale brokerage, Delhi NCR | visits 1 Jun - 23 Nov 2026 | cleaned data (2,710 visits after removing 60 exact duplicates). Change the yellow cells to filter; every figure recalculates from Visits_Clean.", NOTE)
months = sorted({int(r["month"].replace("-", "")) for r in V})
locs = sorted({r["locality"] for r in V}); rms = sorted({r["rm"] for r in V})
db.write("B4", "From month", KL); db.write("C4", months[0], SEL); db.data_validation("C4", {"validate": "list", "source": [str(m) for m in months]})
db.write("D4", "To month", KL); db.write("E4", months[-1], SEL); db.data_validation("E4", {"validate": "list", "source": [str(m) for m in months]})
db.write("F4", "Locality", KL); db.write("G4", "All", SEL); db.data_validation("G4", {"validate": "list", "source": ["All"] + locs})
db.write("H4", "RM", KL); db.write("I4", "All", SEL); db.data_validation("I4", {"validate": "list", "source": ["All"] + rms})
db.write("J4", "CP type", KL); db.write("K4", "All", SEL); db.data_validation("K4", {"validate": "list", "source": ["All", "Individual", "Firm", "Aggregator"]})
db.write("L4", "CP ID", KL); db.write("M4", "All", SEL); db.data_validation("M4", {"validate": "list", "source": "=CP_Leaderboard!$B$5:$B$192", "error_type": "information"})
# helper criteria (hidden row 5)
db.write_formula("G5", '=IF(G4="All","*",G4)', TXT, "*"); db.write_formula("I5", '=IF(I4="All","*",I4)', TXT, "*")
db.write_formula("K5", '=IF(K4="All","*",K4)', TXT, "*"); db.write_formula("M5", '=IF(M4="All","*",M4)', TXT, "*")
db.set_row(4, None, None, {"hidden": True})
BASE = (f'{rng("month")},">="&$C$4,{rng("month")},"<="&$E$4,{rng("locality")},$G$5,{rng("rm")},$I$5,{rng("cp_type")},$K$5,{rng("cp_id")},$M$5')
def CI(*extra): return "COUNTIFS(" + BASE + "".join("," + e for e in extra) + ")"

kp = [("Scheduled visits", "=" + CI(), T["scheduled"], KV), ("Completed visits", "=" + CI(f'{rng("visit_status")},"Done"'), T["done"], KV),
      ("Completion rate", "=IFERROR(C8/B8,0)", T["completion_rate"], KVP), ("No-show rate", "=IFERROR(" + CI(f'{rng("visit_status")},"No-show"') + "/B8,0)", T["no_show_rate"], KVP),
      ("Bookings", "=" + CI(f'{rng("is_booked")},1'), T["bookings"], KV), ("Visit to booking", "=IFERROR(F8/B8,0)", T["visit_to_booking"], KVP),
      ("Registrations", "=" + CI(f'{rng("is_registered")},1'), T["registered"], KV), ("Forfeited", "=" + CI(f'{rng("is_forfeited")},1'), T["forfeited"], KV),
      ("Forfeit % of resolved", "=IFERROR(I8/(H8+I8),0)", T["forfeit_rate_resolved"], KVP), ("Agreement pending", "=" + CI(f'{rng("is_pending")},1'), T["pending"], KV),
      ("Avg days visit to booking", f'=IFERROR(AVERAGEIFS({rng("days_to_book")},' + BASE + f',{rng("is_booked")},1),0)', T["avg_days_to_book"], KVD),
      ("Avg days booking to registry", f'=IFERROR(AVERAGEIFS({rng("days_book_to_reg")},' + BASE + f',{rng("is_registered")},1),0)', T["avg_days_book_to_reg"], KVD)]
for i, (lab, fo, val, fm) in enumerate(kp[:12]):
    cidx = 1 + i
    db.write(6, cidx, lab, KL); db.write_formula(7, cidx, fo, fm, val)
db.set_row(6, 28, None); db.set_row(7, 30)
db.set_column("B:M", 13, f(text_wrap=True))
# Funnel table
r0 = 10
db.write(r0, 1, "Conversion funnel", H2)
fun = [("Scheduled", "=B8", T["scheduled"], None), ("Done", "=C8", T["done"], "B12"), ("Revisit", "=" + CI(f'{rng("is_revisit")},1'), T["revisit"], "B13"),
       ("Offer", "=" + CI(f'{rng("is_offer")},1'), T["offers"], "B13"), ("Booked", "=F8", T["bookings"], "B15"), ("Registered", "=H8", T["registered"], "B16")]
db.write_row(r0 + 1, 1, ["Stage", "Count", "% of scheduled", "Stage conversion", "Base"], HDR)
bases = ["", "Scheduled", "Done", "Done", "Offer", "Booked"]
for i, (s, fo, val, base) in enumerate(fun):
    rr = r0 + 2 + i
    db.write(rr, 1, s, CELL); db.write_formula(rr, 2, fo, NUM, val)
    db.write_formula(rr, 3, f"=IFERROR(C{rr+1}/$C$13,0)", PCT, val / T["scheduled"])
    if base:
        bc = {"B12": 13, "B13": 14, "B15": 16, "B16": 17}[base]
        db.write_formula(rr, 4, f"=IFERROR(C{rr+1}/C{bc},0)", PCT)
    else: db.write(rr, 4, 1, PCT)
    db.write(rr, 5, bases[i], CELL)
db.write(r0 + 8, 1, "Forfeited (post-booking)", CELL); db.write_formula(r0 + 8, 2, "=I8", NUM, T["forfeited"]); db.write(r0 + 8, 5, "Resolved bookings", CELL)
db.write_formula(r0 + 8, 4, "=IFERROR(I8/(H8+I8),0)", PCT, T["forfeit_rate_resolved"])
ch = wb.add_chart({"type": "bar"})
ch.add_series({"name": "Opportunities", "categories": f"=Dashboard!$B${r0+3}:$B${r0+8}", "values": f"=Dashboard!$C${r0+3}:$C${r0+8}",
               "fill": {"color": BLUE}, "gap": 40, "data_labels": {"value": True, "num_format": "#,##0"}})
ch.set_y_axis({"reverse": True, "major_gridlines": {"visible": False}}); ch.set_x_axis({"major_gridlines": {"visible": True, "line": {"color": "#EEF0F3"}}, "num_format": "#,##0"})
ch.set_legend({"none": True}); ch.set_title({"name": "Funnel: scheduled to registered", "name_font": {"size": 11, "color": NAVY}}); ch.set_size({"width": 520, "height": 270})
db.insert_chart(r0, 7, ch)
# Locality and RM blocks (respond to month, RM/locality, CP type, CP filters, but not their own dimension)
def block(r0, title, items, dim_key, other_skip):
    db.write(r0, 1, title, H2)
    db.write_row(r0 + 1, 1, ["Name", "Scheduled", "Done", "No-show %", "Bookings", "Visit to booking", "Registered", "Forfeited", "Pending", "Forfeit % resolved"], HDR)
    base = BASE.replace(f'{rng(dim_key)},{other_skip}', f'{rng(dim_key)},$B{{r}}')
    for i, it in enumerate(items):
        rr = r0 + 2 + i; r1 = rr + 1
        b = base.replace("{r}", str(r1))
        c = lambda *e: "COUNTIFS(" + b + "".join("," + x for x in e) + ")"
        db.write(rr, 1, it, CELL)
        db.write_formula(rr, 2, "=" + c(), NUM); db.write_formula(rr, 3, "=" + c(f'{rng("visit_status")},"Done"'), NUM)
        db.write_formula(rr, 4, f'=IFERROR({c(rng("visit_status") + ",\"No-show\"")}/C{r1},0)', PCT)
        db.write_formula(rr, 5, "=" + c(f'{rng("is_booked")},1'), NUM); db.write_formula(rr, 6, f"=IFERROR(F{r1}/C{r1},0)", PCT)
        db.write_formula(rr, 7, "=" + c(f'{rng("is_registered")},1'), NUM); db.write_formula(rr, 8, "=" + c(f'{rng("is_forfeited")},1'), NUM)
        db.write_formula(rr, 9, "=" + c(f'{rng("is_pending")},1'), NUM); db.write_formula(rr, 10, f"=IFERROR(I{r1}/(H{r1}+I{r1}),0)", PCT)
    return r0 + 2 + len(items)
r1 = block(21, "Locality view (responds to month, RM, CP type and CP filters)", locs, "locality", "$G$5")
ch = wb.add_chart({"type": "bar"})
ch.add_series({"name": "Visit to booking", "categories": f"=Dashboard!$B$24:$B${r1}", "values": f"=Dashboard!$G$24:$G${r1}", "fill": {"color": BLUE}, "gap": 50,
               "data_labels": {"value": True, "num_format": "0.0%"}})
ch.set_legend({"none": True}); ch.set_title({"name": "Visit-to-booking rate by locality", "name_font": {"size": 11, "color": NAVY}})
ch.set_x_axis({"num_format": "0%", "major_gridlines": {"visible": True, "line": {"color": "#EEF0F3"}}}); ch.set_y_axis({"reverse": True}); ch.set_size({"width": 520, "height": 330})
db.insert_chart(21, 12, ch)
r2 = block(r1 + 2, "Relationship Manager view (responds to month, locality, CP type and CP filters)", rms, "rm", "$I$5")
ch = wb.add_chart({"type": "bar"})
ch.add_series({"name": "Visit to booking", "categories": f"=Dashboard!$B${r1+5}:$B${r2}", "values": f"=Dashboard!$G${r1+5}:$G${r2}", "fill": {"color": BLUE}, "gap": 50,
               "data_labels": {"value": True, "num_format": "0.0%"}})
ch.set_legend({"none": True}); ch.set_title({"name": "Visit-to-booking rate by RM", "name_font": {"size": 11, "color": NAVY}})
ch.set_x_axis({"num_format": "0%", "major_gridlines": {"visible": True, "line": {"color": "#EEF0F3"}}}); ch.set_y_axis({"reverse": True}); ch.set_size({"width": 520, "height": 300})
db.insert_chart(r1 + 2, 12, ch)
ch = wb.add_chart({"type": "bar", "subtype": "stacked"})
for k, nm, colr in ((7, "Registered", BLUE), (8, "Forfeited", ORANGE), (9, "Pending", "#00B894")):
    L = xlsxwriter.utility.xl_col_to_name(k)
    ch.add_series({"name": nm, "categories": f"=Dashboard!$B${r1+5}:$B${r2}", "values": f"=Dashboard!${L}${r1+5}:${L}${r2}", "fill": {"color": colr}, "gap": 50})
ch.set_title({"name": "Booking outcomes by RM", "name_font": {"size": 11, "color": NAVY}}); ch.set_y_axis({"reverse": True}); ch.set_legend({"position": "bottom"}); ch.set_size({"width": 520, "height": 300})
db.insert_chart(r2 + 2, 12, ch)
# CP segment summary on dashboard
rs = r2 + 2
db.write(rs, 1, "CP segments (full period)", H2)
segnames = ["E. Consistent high performer", "C. Hidden high potential", "B. Fast closer", "F. Converts but forfeits", "A. High volume, low conversion", "D. Dormant - lapsed", "D. Dormant - never activated", "Core / monitor"]
db.write_row(rs + 1, 1, ["Segment", "CPs (any)", "CP IDs"], HDR)
for i, s in enumerate(segnames):
    ids = [c["cp_id"] for c in R["cp"] if s in c["segments"]]
    db.write(rs + 2 + i, 1, s, CELL); db.write(rs + 2 + i, 2, len(ids), NUM)
    db.write(rs + 2 + i, 3, ", ".join(ids) if len(ids) <= 30 else ", ".join(ids[:30]) + f" ... (+{len(ids)-30}; see CP_Segments)", CELL)
db.activate()

# ------------------------------------------------------------------ CP_Leaderboard
lb = wb.add_worksheet("CP_Leaderboard"); lb.freeze_panes(4, 2)
lb.write("A1", "CP leaderboard and profile (all 240 CPs; active CPs ranked by priority score)", H1)
lb.write("A2", "Priority score = 40% adjusted booking rate + 30% expected registrations + 15% volume + 15% low forfeiture (percentile ranks among active CPs). Adjusted rate = (bookings + 20 x 4.91%) / (visits + 20).", NOTE)
heads = ["Rank", "CP ID", "CP name", "Type", "Home locality", "App user", "Team", "Exp yrs", "Volume tier", "Primary segment", "All segments",
         "Scheduled", "Done", "No-show", "Gate rej.", "Cancelled", "Completion %", "No-show %", "Revisit visits", "Revisit % of done", "Offers", "Offer % of done",
         "Bookings", "Registered", "Forfeited", "Pending", "Visit to booking", "Done to booking", "Visit to registration", "Booking to reg. (resolved)", "Forfeit % (resolved)",
         "Adj. booking rate", "Avg token", "Median token", "Avg days to book", "Median days to book", "Avg days booking to reg.", "Booked value (Rs lakh)",
         "Feedback capture %", "First visit", "Last visit", "Days since last visit", "Visits last 60d", "Priority score", "Recommended action"]
keys = ["rank", "cp_id", "cp_name", "cp_type", "home_locality", "app_user", "team_size", "experience_yrs", "volume_tier", "primary_segment", "segments",
        "scheduled", "done", "no_show", "gate_rejected", "cancelled", "completion_rate", "no_show_rate", "revisit", "revisit_rate", "offers", "offer_rate",
        "bookings", "registered", "forfeited", "pending", "visit_to_booking", "done_to_booking", "visit_to_registration", "reg_rate_resolved", "forfeit_rate_resolved",
        "adj_booking_rate", "avg_token", "median_token", "avg_days_to_book", "median_days_to_book", "avg_days_book_to_reg", "booked_value_lakh",
        "feedback_capture", "first_visit", "last_visit", "days_since_last_visit", "visits_last_60d", "priority_score", "recommended_action"]
pk = {"completion_rate", "no_show_rate", "revisit_rate", "offer_rate", "visit_to_booking", "done_to_booking", "visit_to_registration", "reg_rate_resolved", "forfeit_rate_resolved", "adj_booking_rate", "feedback_capture"}
fm = [PCT if k in pk else RUPEE if k in ("avg_token", "median_token") else DEC if k in ("avg_days_to_book", "median_days_to_book", "avg_days_book_to_reg", "booked_value_lakh", "priority_score") else NUM if k in ("rank", "team_size", "experience_yrs", "scheduled", "done", "no_show", "gate_rejected", "cancelled", "revisit", "offers", "bookings", "registered", "forfeited", "pending", "days_since_last_visit", "visits_last_60d") else CELL for k in keys]
cps = sorted(R["cp"], key=lambda c: (c["rank"] is None, c["rank"] or 0, c["cp_id"]))
rows = [[(", ".join(c[k]) if k == "segments" else (c[k] if not (k in pk and c["scheduled"] == 0) else None)) for k in keys] for c in cps]
end = table(lb, 3, 0, heads, rows, fm)
lb.set_row(3, 42); lb.autofilter(3, 0, end - 1, len(heads) - 1)
for j, w in enumerate([5, 7, 16, 10, 17, 6, 5, 6, 11, 26, 30] + [8] * 33 + [60]): lb.set_column(j, j, w)
lb.conditional_format(4, 26, end - 1, 26, {"type": "data_bar", "bar_color": "#84B9F3", "bar_solid": True})
lb.conditional_format(4, 43, end - 1, 43, {"type": "data_bar", "bar_color": "#84B9F3", "bar_solid": True})
lb.conditional_format(4, 30, end - 1, 30, {"type": "cell", "criteria": ">=", "value": 0.5, "format": f(font_color="#9B1C1C", bold=True)})

# ------------------------------------------------------------------ CP_Segments
sg = wb.add_worksheet("CP_Segments")
sg.write("A1", "CP segmentation: criteria, members and strategy", H1)
TH = R["thresholds"]
crit = {
 "E. Consistent high performer": ("25+ visits AND visit-to-booking >= 1.5x network (>= 7.4%) AND forfeiture (resolved) <= network 31.7% AND active in last 45 days", "Give them more inventory exposure and priority on qualified leads. Assign a named RM and run a monthly business review."),
 "C. Hidden high potential": ("<25 visits AND >= 2 bookings AND small-sample-adjusted booking rate >= 1.25x network (6.1%) AND forfeits < half of bookings", "Allocate more qualified leads (e.g. +5 per month). Re-test after 60 days, since a small sample can flatter results."),
 "B. Fast closer": (">= 2 bookings AND median days from visit to booking <= 5 (network median is 10)", "Relationship management, first look at fresh inventory. Check token size and loan eligibility on same-week bookings."),
 "F. Converts but forfeits": (">= 3 bookings AND >= 50% of resolved bookings forfeited", "Review booking quality: confirm loan eligibility before token, set a minimum token of Rs 1 lakh, and have the RM call within 7 days of booking."),
 "A. High volume, low conversion": ("25+ visits AND visit-to-booking below network average 4.91%", "Sales training on qualification and objection handling, visit-confirmation calls, budget-fit checks. CPs with 0 bookings get lower lead priority until they convert. None removed."),
 "D. Dormant - lapsed": ("Had visits, but none in the last 45 days of data (since 9 Oct 2026)", "Reactivation: RM call, targeted inventory in their home locality, and a one-time incentive for a visit in the next 30 days."),
 "D. Dormant - never activated": ("Onboarded but zero visits between Jun and Nov 2026", "Activation campaign: onboarding refresh and app training. Review partners who stay inactive after 90 days."),
 "Core / monitor": ("Active CPs that meet none of the rules above (mostly small samples)", "Standard allocation. Re-score monthly."),
}
row = 2
for s, (c_, a_) in crit.items():
    mem = [c for c in R["cp"] if s in c["segments"]]
    vis = sum(c["scheduled"] for c in mem); bk = sum(c["bookings"] for c in mem); rg = sum(c["registered"] for c in mem); fo = sum(c["forfeited"] for c in mem)
    sg.write(row, 0, s, H2); sg.write(row, 3, f"{len(mem)} CPs | {vis:,} visits | {bk} bookings | {rg} registered | {fo} forfeited" + (f" | visit-to-booking {bk/vis:.1%}" if vis else ""), NOTE)
    sg.write(row + 1, 0, "Rule", KL); sg.merge_range(row + 1, 1, row + 1, 9, c_, WRAP)
    sg.write(row + 2, 0, "Strategy", KL); sg.merge_range(row + 2, 1, row + 2, 9, a_, WRAP); sg.set_row(row + 2, 28)
    if s.startswith("D. Dormant - never") or s == "Core / monitor":
        sg.write(row + 3, 0, "CP IDs", KL); sg.merge_range(row + 3, 1, row + 3, 9, ", ".join(c["cp_id"] for c in mem), WRAP); sg.set_row(row + 3, 60)
        row += 6; continue
    hh = ["CP ID", "Type", "Scheduled", "No-show %", "Bookings", "Registered", "Forfeited", "Pending", "Visit to booking", "Median days to book", "Days since last visit", "Rank", "Action"]
    rr = [[c["cp_id"], c["cp_type"], c["scheduled"], c["no_show_rate"], c["bookings"], c["registered"], c["forfeited"], c["pending"], c["visit_to_booking"], c["median_days_to_book"], c["days_since_last_visit"], c["rank"], c["recommended_action"]]
          for c in sorted(mem, key=lambda c: -c["scheduled"])]
    row = table(sg, row + 3, 0, hh, rr, [CELL, CELL, NUM, PCT, NUM, NUM, NUM, NUM, PCT, DEC, NUM, NUM, CELL]) + 2
sg.set_column(0, 0, 26); sg.set_column(1, 11, 11); sg.set_column(12, 12, 70)

# ------------------------------------------------------------------ Funnel_Analysis
fa = wb.add_worksheet("Funnel_Analysis"); fa.set_column(0, 0, 34); fa.set_column(1, 16, 12)
fa.write("A1", "CRM funnel and driver analysis (full period, cleaned data)", H1)
r = 2
fa.write(r, 0, "Funnel", H2); r += 1
r = table(fa, r, 0, ["Stage", "Count", "% of scheduled", "Stage conversion", "Lost vs previous stage"],
          [[x["stage"], x["count"], x["pct_of_scheduled"], x["stage_conversion"], x["drop"]] for x in R["funnel"]] +
          [["Forfeited (post-booking)", T["forfeited"], T["forfeited"] / T["scheduled"], T["forfeit_rate_resolved"], None],
           ["Agreement pending (unresolved)", T["pending"], T["pending"] / T["scheduled"], None, None]], [CELL, NUM, PCT, PCT, NUM])
fa.write(r, 0, "Note: the strict funnel treats Revisit as a stage, but 55 of 133 bookings had no revisit. Offer % of Done is 8.0%; booking to registration uses resolved bookings (71 / 104 = 68.3%).", NOTE); r += 2
an = R["analyses"]
def grp(title, key, base_note, cols_):
    global r
    fa.write(r, 0, title, H2); fa.write(r, 4, base_note, NOTE); r += 1
    hdr = ["Group"] + [c[0] for c in cols_]
    rows_ = [[str(g["group"])] + [g[c[1]] for c in cols_] for g in an[key]]
    r = table(fa, r, 0, hdr, rows_, [CELL] + [c[2] for c in cols_]) + 1
std = [("Scheduled", "scheduled", NUM), ("Done", "done", NUM), ("No-show %", "no_show_rate", PCT), ("Bookings", "bookings", NUM), ("Visit to booking", "visit_to_booking", PCT),
       ("Done to booking", "done_to_booking", PCT), ("Registered", "registered", NUM), ("Forfeited", "forfeited", NUM), ("Pending", "pending", NUM), ("Forfeit % resolved", "forfeit_rate_resolved", PCT)]
bk_ = [("Bookings", "bookings", NUM), ("Registered", "registered", NUM), ("Forfeited", "forfeited", NUM), ("Pending", "pending", NUM), ("Forfeit % resolved", "forfeit_rate_resolved", PCT), ("Median days to book", "median_days_to_book", DEC)]
grp("Days between lead and visit vs no-show", "lead_time_vs_status", "base: all scheduled visits", std)
grp("Revisit count vs conversion", "revisit_vs_conversion", "base: completed visits", std)
grp("Feedback vs conversion", "feedback_vs_conversion", "base: completed visits", std)
grp("Budget fit (budget / listed price) vs conversion", "budget_fit_vs_conversion", "base: all scheduled visits", std)
grp("CP volume tier", "volume_tier", "base: all scheduled visits", std)
grp("CP type", "cp_type", "base: all scheduled visits", std)
grp("CP app user", "app_user", "base: all scheduled visits", std)
grp("Property configuration", "config", "base: all scheduled visits", std)
grp("Month of visit (Oct-Nov not yet mature)", "month", "base: all scheduled visits", std)
grp("Token amount vs booking outcome", "token_vs_outcome", "base: bookings", bk_)
grp("Token as % of offer price vs outcome", "token_pct_vs_outcome", "base: bookings", bk_)
grp("Days from visit to booking vs outcome", "days_to_book_vs_outcome", "base: bookings", bk_)
grp("Feedback at visit vs booking outcome", "feedback_vs_outcome_booked", "base: bookings", bk_)
grp("Revisit vs booking outcome", "revisit_vs_outcome_booked", "base: bookings", bk_)
fa.write(r, 0, "Significance tests (two-proportion z-test)", H2); r += 1
r = table(fa, r, 0, ["Comparison", "Metric", "Group 1", "Rate 1", "Group 2", "Rate 2", "z", "p-value", "Significant at 5%"],
          [[t["test"], t["metric"], t["group1"], t["rate1"], t["group2"], t["rate2"], t["z"], t["p_value"], "Yes" if t["significant_5pct"] else "No"] for t in an["significance_tests"]],
          [CELL, CELL, CELL, PCT, CELL, PCT, DEC, f(border=1, border_color="#E3E5E9", num_format="0.0000"), CELL])
fa.write(r + 1, 0, f"CP-level correlations (CPs with 10+ visits, n={an['n_cps_for_corr']}): revisit rate vs done-to-booking r={an['corr_cp_revisit_rate_vs_booking']}; feedback capture vs done-to-booking r={an['corr_cp_feedback_capture_vs_booking']}; no-show rate vs done-to-booking r={an['corr_cp_noshow_vs_done_to_booking']}; volume vs booking rate r={an['corr_cp_volume_vs_booking_rate']}. Correlation, not causation.", NOTE)

# ------------------------------------------------------------------ Locality_RM
lr = wb.add_worksheet("Locality_RM"); lr.set_column(0, 0, 20); lr.set_column(1, 20, 11)
lr.write("A1", "Locality and Relationship Manager performance (full period)", H1)
lcols = [("City", "city", CELL), ("Scheduled", "scheduled", NUM), ("Done", "done", NUM), ("No-show %", "no_show_rate", PCT), ("Gate rejected", "gate_rejected", NUM), ("Revisit % of done", "revisit_rate", PCT),
         ("Bookings", "bookings", NUM), ("Visit to booking", "visit_to_booking", PCT), ("Adj. booking rate", "adj_booking_rate", PCT), ("Registered", "registered", NUM), ("Forfeited", "forfeited", NUM),
         ("Pending", "pending", NUM), ("Forfeit % resolved", "forfeit_rate_resolved", PCT), ("Avg token", "avg_token", RUPEE), ("Median days to book", "median_days_to_book", DEC),
         ("Avg listed price (L)", "avg_listed_price", DEC), ("Feedback capture", "feedback_capture", PCT)]
r = table(lr, 2, 0, ["Locality"] + [c[0] for c in lcols], [[l["group"]] + [l[c[1]] for c in lcols] for l in sorted(R["locality"], key=lambda x: -x["scheduled"])], [CELL] + [c[2] for c in lcols])
lr.conditional_format(3, 8, r - 1, 8, {"type": "3_color_scale", "min_color": "#F8D7C4", "mid_color": "#FFFFFF", "max_color": "#B6D5F8"})
r += 2
rcols = [c for c in lcols if c[1] not in ("city", "avg_listed_price")] + [("Avg days to book", "avg_days_to_book", DEC), ("Avg days booking to reg.", "avg_days_book_to_reg", DEC)]
r2_ = table(lr, r, 0, ["RM"] + [c[0] for c in rcols], [[x["group"]] + [x[c[1]] for c in rcols] for x in R["rm"]], [CELL] + [c[2] for c in rcols])
lr.write(r2_ + 1, 0, "RM check: every RM handles a similar CP mix (62-69% of visits from large CPs). Observed vs expected bookings given each RM's CP mix: RM-01 0.59x, RM-07 0.69x, RM-02 1.25x, RM-03 1.18x.", NOTE)

# ------------------------------------------------------------------ Data quality & dictionary
dqs = wb.add_worksheet("Data_Quality_Log"); dqs.write("A1", "Data quality log", H1)
dqs.write("A2", f"Raw Visits rows: {R['meta']['raw_visits']:,} | cleaned: {R['meta']['clean_visits']:,} | CP master: {R['meta']['cps']} | properties: {R['meta']['properties']}. Original values preserved (locality_raw column; source file unchanged).", NOTE)
e = table(dqs, 3, 0, ["#", "Issue", "Affected column", "Records", "Business impact", "Treatment in this analysis", "Recommended correction"],
          [[i + 1, x["issue"], x["column"], x["records"], x["impact"], x["treatment"], x["recommendation"]] for i, x in enumerate(R["dq"])], [NUM, CWRAP, CWRAP, NUM, CWRAP, CWRAP, CWRAP])
for j, w in enumerate([4, 45, 22, 9, 45, 40, 45]): dqs.set_column(j, j, w)
dd = wb.add_worksheet("Data_Dictionary"); dd.write("A1", "Data dictionary", H1)
DICT = [
 ("Visits", "visit_id", "Text", "Visit opportunity ID (intended primary key; 60 duplicated rows found)."),
 ("Visits", "lead_created_on", "Date", "Date the buyer lead was created by the CP."),
 ("Visits", "visit_scheduled_on", "Date", "Date the site visit was scheduled for. Used as the visit date for all time analysis."),
 ("Visits", "cp_id", "Text", "Channel Partner who brought the buyer. Foreign key to CP_Master (all 2,710 match)."),
 ("Visits", "property_id", "Text", "Resale property visited. Foreign key to Properties (all match)."),
 ("Visits", "locality", "Text", "Locality of the property. Cleaned to canonical case; equals the Properties locality."),
 ("Visits", "rm", "Text", "Relationship Manager accompanying the visit. Blank values are labelled 'Unassigned'."),
 ("Visits", "buyer_budget_lakh", "Number (Rs lakh)", "Buyer's stated budget."),
 ("Visits", "visit_status", "Category", "Done / No-show / Gate rejected / Cancelled."),
 ("Visits", "revisit_count", "Integer 0-3", "Number of revisits after the first visit (only on Done visits)."),
 ("Visits", "feedback", "Category", "Buyer feedback after the visit: Liked, Price high, Thinking, Location issue, Loan issue, Layout issue. Blank = not captured."),
 ("Visits", "offer_price_lakh", "Number (Rs lakh)", "Offer made by the buyer. Present means the buyer reached the Offer stage."),
 ("Visits", "booking_date", "Date", "Date the token was paid. Present means Booked."),
 ("Visits", "token_amount", "Rs", "Token paid at booking: 25k, 50k, 1L or 2L."),
 ("Visits", "booking_status", "Category", "Registered / Forfeited / Agreement pending (post-booking outcome)."),
 ("Visits", "registry_date", "Date", "Property registration date. Present only for Registered."),
 ("Derived", "is_done / is_revisit / is_offer / is_booked / is_registered / is_forfeited / is_pending", "0/1", "Stage flags used for funnel counts."),
 ("Derived", "days_to_book", "Days", "booking_date minus visit_scheduled_on ('days to close')."),
 ("Derived", "days_book_to_reg", "Days", "registry_date minus booking_date."),
 ("Derived", "lead_to_visit_days", "Days", "visit_scheduled_on minus lead_created_on."),
 ("Derived", "budget_fit", "Ratio", "buyer_budget_lakh / listed_price_lakh."),
 ("Derived", "token_pct_offer", "%", "token_amount / offer price."),
 ("Derived", "month", "YYYYMM", "Visit month, used by the dashboard filters."),
 ("CP_Master", "cp_id, cp_name, cp_type, city, home_locality, onboarded_on, team_size, experience_yrs, app_user", "Mixed", "Partner attributes. cp_type: Individual / Firm / Aggregator; app_user Y/N."),
 ("Properties", "property_id, city, locality, config, listed_price_lakh, listed_on", "Mixed", "Inventory attributes. Locality master used for cleaning."),
 ("KPI", "Visit-to-booking rate", "%", "Bookings / scheduled visits (all records after de-duplication)."),
 ("KPI", "Completion rate / No-show rate", "%", "Done / scheduled; No-show / scheduled."),
 ("KPI", "Revisit rate / Offer rate", "%", "Visits with revisit >= 1 / Done; offers / Done."),
 ("KPI", "Registration rate (resolved) / Forfeiture rate (resolved)", "%", "Registered / (Registered + Forfeited); Forfeited / (Registered + Forfeited). Pending bookings are excluded until resolved."),
 ("KPI", "Adjusted booking rate", "%", "(bookings + 20 x network rate) / (visits + 20). Pulls small samples toward the 4.91% network average so 1-visit CPs are not over-ranked."),
 ("KPI", "Priority score", "0-100", "Percentile blend: 40% adjusted booking rate, 30% expected registrations (registered + 68% of pending), 15% volume, 15% low forfeiture (shrunk)."),
]
table(dd, 2, 0, ["Table", "Field", "Type", "Business meaning / definition"], [list(x) for x in DICT], [CELL, CWRAP, CELL, CWRAP], [11, 40, 15, 100])

rd = wb.add_worksheet("README"); rd.hide_gridlines(2); rd.set_column(0, 0, 110)
lines = ["How to use this workbook", "",
 "Dashboard: change the yellow filter cells (month range, locality, RM, CP type, CP ID). KPIs, funnel, locality and RM tables and the charts recalculate from Visits_Clean.",
 "CP_Leaderboard: profile of all 240 CPs (visit, conversion, forfeiture, token and speed metrics), segment, priority rank and recommended action. Use the filter arrows.",
 "CP_Segments: the rule behind each segment, the member CP IDs with supporting metrics, and the strategy for each group.",
 "Funnel_Analysis: funnel plus driver cuts (lead time, revisits, feedback, budget fit, token, days to book) and significance tests.",
 "Locality_RM: locality and RM performance tables. Data_Quality_Log and Data_Dictionary: issues found, how each was treated, and field definitions.",
 "Visits_Clean: 2,710 de-duplicated visit records with derived fields. The source file is unchanged and raw locality values are kept in locality_raw.",
 "", "Google Sheets: File > Import > Upload this .xlsx (or open it from Drive and choose File > Save as Google Sheets). The dropdowns and formulas carry over.",
 "Reproduce: python analysis/engine.py, then build_workbook.py and build_dashboard.py (openpyxl, xlsxwriter)."]
for i, l in enumerate(lines): rd.write(i, 0, l, H1 if i == 0 else TXT)
wb.worksheets_objs.sort(key=lambda w: ["Dashboard", "README", "CP_Leaderboard", "CP_Segments", "Funnel_Analysis", "Locality_RM", "Data_Quality_Log", "Data_Dictionary", "Visits_Clean"].index(w.name))
wb.close(); print("wrote", OUT)

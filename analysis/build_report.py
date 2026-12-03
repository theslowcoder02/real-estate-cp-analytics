"""Builds outputs/report.html (source for the Word / PDF submission report). Numbers are pulled from results.json / impact.json where tabular."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); OUTD = os.path.join(os.path.dirname(HERE), "outputs")
R = json.load(open(os.path.join(HERE, "results.json"))); I = json.load(open(os.path.join(HERE, "impact.json")))
T = R["totals"]; CP = {c["cp_id"]: c for c in R["cp"]}
DASH = os.environ.get("DASH_URL", "[Paste dashboard link here]")
SHEET = os.environ.get("SHEET_URL", "[Paste Google Sheets link here]")
p = lambda x, d=1: f"{x*100:.{d}f}%"

def tbl(head, rows, widths=None, cls=""):
    h = "".join(f'<th{(" width=" + str(widths[i]) + "%") if widths else ""}>{x}</th>' for i, x in enumerate(head))
    b = "".join("<tr>" + "".join(f'<td{(" width=" + str(widths[i]) + "%") if widths else ""}>{c}</td>' for i, c in enumerate(r)) + "</tr>" for r in rows)
    return f'<table class="{cls}" width="100%"><tr>{h}</tr>{b}</table>'
def img(name, w=640): return f'<p class="img"><img src="img/{name}" width="{w}"></p>'
def ins(title, obs, ev, imp, rec):
    k = lambda lab, txt: f'<tr><td class="k" width="17%">{lab}</td><td width="83%">{txt}</td></tr>'
    return (f'<div class="ins"><p class="ih">{title}</p><table class="oer" width="100%">' + k("Observation", obs) + k("Evidence", ev)
            + k("Implication", imp) + k("Recommendation", rec) + '</table></div>')
def cprow(cid, extra=""):
    c = CP[cid]
    return [f"<b>{cid}</b>", c["cp_type"], c["scheduled"], c["bookings"], c["registered"], c["forfeited"], c["pending"], p(c["visit_to_booking"]),
            "-" if c["median_days_to_book"] is None else f'{c["median_days_to_book"]:g}', c["rank"], extra]
PB = '<div class="pb" style="page-break-before:always"></div>'

css = """
@page{size:A4;margin:15mm 15mm 16mm}
.pb{break-before:page;page-break-before:always;height:0}
.ins,.box,tr,.img{break-inside:avoid;page-break-inside:avoid}h2,h3,.ih{break-after:avoid;page-break-after:avoid}
body{font-family:Calibri,'Segoe UI',Arial,sans-serif;font-size:10.5pt;color:#191919;line-height:1.35}
h1{font-size:20pt;color:#13294B;margin:0 0 4pt}h2{font-size:14pt;color:#13294B;border-bottom:1.5pt solid #257DE0;padding-bottom:2pt;margin:16pt 0 6pt}
h3{font-size:11.5pt;color:#13294B;margin:10pt 0 4pt}p{margin:0 0 6pt}
table{border-collapse:collapse;width:100%;margin:4pt 0 8pt;font-size:9pt}th{background:#13294B;color:#fff;text-align:left;padding:3pt 4pt;border:0.5pt solid #13294B}
td{padding:2.5pt 4pt;border:0.5pt solid #D0D4DA;vertical-align:top}.small{font-size:8.5pt;color:#5F6368}
.ins{margin:6pt 0 10pt}.ih{font-weight:bold;color:#13294B;font-size:11pt;margin:0 0 2pt}.oer td{font-size:9.5pt}.oer td.k{width:16%;background:#EEF3FB;font-weight:bold;color:#13294B}
.kpi td{text-align:center;background:#F5F6F8;border:0.5pt solid #E3E5E9}.kpi .v{font-size:16pt;font-weight:bold;color:#13294B}.kpi .l{font-size:8pt;color:#5F6368}
.box{background:#EEF3FB;border-left:3pt solid #257DE0;padding:6pt 8pt;margin:6pt 0}
.img{text-align:center;margin:4pt 0}.cover{margin-top:120pt}.cover .t{font-size:28pt;color:#13294B;font-weight:bold;line-height:1.15}
.cover .s{font-size:14pt;color:#257DE0;margin-top:8pt}.cover .m{font-size:10.5pt;color:#5F6368;margin-top:40pt}
"""

H = []
# ---------------------------------------------------------------- cover
H.append(f"""<div class="cover"><p class="t">Channel Partner Profiling, CRM Funnel Efficiency &amp; Conversion Plan</p>
<p class="s">Data Analyst Intern Assessment &middot; Resale brokerage, Delhi NCR</p>
<p class="m">Prepared by: [Your Name]<br>Submitted: 4 December 2026<br>Data: CRM sample export (Visits, CP_Master, Properties), visits scheduled 1 June to 23 November 2026, outcomes to 30 November 2026<br><br>
<b>Dashboard:</b> {DASH}<br><b>Analysis workbook (Google Sheets):</b> {SHEET}</p>
<p class="m">Contents: 1 Executive summary &middot; 2 Data &amp; method &middot; 3 Data quality &middot; 4 CP profiling &middot; 5 Recommended CPs &middot; 6 CRM funnel &middot; 7 Locality &amp; RM &middot; 8 Key findings &middot; 9 Dashboard &middot; 10 Action plan &middot; 11 CRM roadmap &middot; 12 Management recommendations &middot; Appendix</p></div>{PB}""")

# ---------------------------------------------------------------- 1 exec summary
kp = [("2,710", "scheduled visits"), (p(T["completion_rate"]), "completed"), ("133", "bookings (4.9%)"), ("71", "registrations (2.6%)"), ("33", "forfeited (31.7% of resolved)"), ("29", "agreement pending")]
H.append("<h2>1. Executive summary</h2>")
H.append('<table class="kpi"><tr>' + "".join(f'<td><div class="v">{v}</div><div class="l">{l}</div></td>' for v, l in kp) + "</tr></table>")
H.append(f"""<p>In six months, CPs scheduled 2,710 visit opportunities. These produced 133 bookings and 71 registrations, so only <b>2.6% of scheduled visits</b> ended in a registered sale. Of the bookings that have resolved, <b>one in three was forfeited</b>. Five findings explain most of the gap:</p>
<ol>
<li><b>Lead volume sits with the CPs that convert worst.</b> 23 high-volume CPs generate 53% of all visits (1,446) but book only 1.6% of them. In contrast, the 14 CPs in the top two segments book 17.4% of their 322 visits and deliver 45% of all registrations. Seven CPs made 443 visits with no booking at all.</li>
<li><b>One visit in three never happens.</b> 35% of scheduled visits are not completed (26.8% no-shows). The no-show rate climbs from 18% when the visit is held on the day the lead arrives to 49% when it is held 6&ndash;7 days later.</li>
<li><b>Follow-up after the visit drives bookings, but it is inconsistent.</b> Completed visits with no feedback logged (461, or 26%) produced zero bookings. Buyers who revisit book at 14.6%, against 4.5% after a single visit, yet only 30% of buyers are brought back.</li>
<li><b>Weak bookings are the ones that get forfeited.</b> Tokens under &#8377;1 lakh forfeit 44% of resolved bookings, against 24% for tokens of &#8377;1 lakh or more. Bookings made 11&ndash;30 days after the visit forfeit 48%.</li>
<li><b>Gaps between RMs are real.</b> RM-01 and RM-07 book 3.0% and 2.9% of visits, against 5.1&ndash;6.6% for the other RMs. This holds even though every RM handles the same CP mix.</li></ol>
<div class="box"><b>Recommended five actions</b> (detail in section 10): (1) qualify buyers and confirm visits before they happen; (2) make post-visit feedback mandatory and add a revisit workflow; (3) allocate leads by CP performance; (4) add a booking-quality gate (minimum token, loan check); (5) track bookings through to registration and coach the two weakest RMs.<br>
<b>Estimated combined impact (target, not guaranteed):</b> about +40 to +55 bookings and +8 fewer forfeitures per six months, which would take registrations from 71 to roughly 100&ndash;110. Assumptions are in section 10.</div>
<p><b>CPs to target now:</b> invest in CP205, CP157, CP224 and CP079 (proven at scale). Grow CP122, CP113, CP049, CP225, CP195 and CP187 (high conversion, low volume). Retrain the 23 high-volume, low-conversion CPs rather than drop them.</p>{PB}""")

# ---------------------------------------------------------------- 2 data & method
H.append("<h2>2. Dataset overview and methodology</h2>")
H.append(tbl(["Tab", "Records", "Key", "Use in analysis"], [
    ["Visits", "2,770 rows (2,710 after de-duplication), 16 columns", "visit_id", "One row per buyer-property visit opportunity. Holds the funnel stages from visit status through registration."],
    ["CP_Master", "240 CPs, 9 columns (+17 blank)", "cp_id", "CP attributes (type, home locality, team size, experience, app user)."],
    ["Properties", "180 properties, 6 columns (+20 blank)", "property_id", "Locality master, configuration and listed price."]], [14, 28, 10, 48]))
H.append("""<p><b>Joins validated:</b> all 2,710 visits match a CP and a property, and visit locality equals property locality after fixing letter case. <b>Unit of analysis:</b> there is no buyer ID, so each visit row is treated as one buyer-property opportunity. Unique buyers and repeat buyers cannot be measured.</p>
<p><b>Funnel stage definitions:</b> Scheduled = every record. Done = status &ldquo;Done&rdquo;. Revisit = revisit_count &ge; 1. Offer = offer price recorded. Booked = booking date recorded. Registered = status &ldquo;Registered&rdquo;. Forfeited is tracked separately as a post-booking outcome.</p>
<p><b>Denominators:</b> visit-level rates (completion, no-show, booking) use scheduled visits. Revisit and offer rates use completed visits. Registration and forfeiture rates use <i>resolved</i> bookings (registered + forfeited, n = 104), because the 29 &ldquo;Agreement pending&rdquo; bookings have no outcome yet. Days to close = visit date to booking date.</p>
<p><b>Small samples:</b> most CPs have fewer than 10 visits, so CP rankings use a shrunk booking rate: (bookings + 20 &times; 4.91%) / (visits + 20). This keeps a CP with 1 visit and 1 booking from ranking above a CP with 50 visits and 8 bookings. Group differences were tested with two-proportion z-tests (appendix). Correlation is not treated as causation.</p>
<p><b>Tools:</b> Python (openpyxl, numpy, matplotlib) in a reproducible script (<i>analysis/engine.py</i>). Excel/Google Sheets workbook with a formula-driven dashboard. Self-contained interactive HTML dashboard. All dashboard figures were reconciled to the script output (section 9).</p>""")

# ---------------------------------------------------------------- 3 data quality
H.append("<h2>3. Data cleaning and quality assessment</h2>")
dq = R["dq"]
H.append(tbl(["#", "Issue", "Records", "Business impact", "Treatment / fix"],
    [[i + 1, d["issue"], f'{d["records"]:,}', d["impact"], f'<b>Done:</b> {d["treatment"]}<br><b>Fix:</b> {d["recommendation"]}'] for i, d in enumerate(dq) if i < 13], [3, 27, 7, 30, 33]))
H.append("""<p><b>Process gaps (fields that should exist but don't):</b> buyer ID; reason for no-show, cancellation or gate rejection; offer date and offer status; agreement date; loan status; forfeiture reason and amount; dated revisit activity; and follow-up task logs. These gaps explain why the data can show <i>where</i> buyers drop out but not <i>why</i>. Every original value was kept: the source file is unchanged and raw localities are stored in <i>locality_raw</i>.</p>""" + PB)

# ---------------------------------------------------------------- 4 CP profiling
H.append("<h2>4. Channel Partner profiling and segmentation</h2>")
H.append("""<p>All 240 CPs were profiled on 40+ metrics (full table in the workbook, tab CP_Leaderboard). Visit volume is <b>bimodal</b>: 157 CPs have 1&ndash;15 visits, 31 have 25&ndash;81, and none fall in between. So 25+ visits marks a &ldquo;large CP&rdquo;, which is cleaner than an arbitrary percentile. 52 CPs had no visits at all.</p>""")
H.append(img("chart_cp_scatter.png", 620))
H.append(ins("Large CPs bring most of the volume but convert at half the network rate",
    "Visit-to-booking rate falls as CP volume rises.",
    "Large CPs (31): 1,774 visits, 3.8% booked, 29.8% no-show. All other active CPs: 936 visits, 6.9% booked, 21.1% no-show (both differences p&lt;0.001). The 23 CPs in segment A complete visits, but only 3.1% of their completed visits lead to an offer, against 26% for top-segment CPs.",
    "Lead and RM time is concentrated on the least productive partners. Their problem is <i>buyer-property fit after the visit</i> (they rarely get an offer), not only no-shows.",
    "Do not cut volume. Make large CPs pre-qualify buyers (budget fit, loan readiness) before a visit is accepted, and route extra leads and inventory to proven converters."))
segrows = []
seginfo = [("E. Consistent high performer", "25+ visits; booking rate &ge; 1.5&times; network (&ge; 7.4%); forfeiture &le; 31.7%; active", "More inventory exposure, first look at new listings, priority leads, named RM, monthly review"),
           ("C. Hidden high potential", "&lt; 25 visits; &ge; 2 bookings; shrunk booking rate &ge; 1.25&times; network; forfeits &lt; half of bookings", "Better lead allocation (+5 qualified leads per month each); re-score after 60 days"),
           ("B. Fast closer", "&ge; 2 bookings; median &le; 5 days from visit to booking (network median 10)", "Relationship management; share fresh stock first; verify token and loan on fast deals"),
           ("F. Converts but forfeits", "&ge; 3 bookings; &ge; 50% of resolved bookings forfeited", "Booking-quality review: loan pre-check, minimum token, RM call within 7 days"),
           ("A. High volume, low conversion", "25+ visits; booking rate below 4.91% network", "Sales training and pre-qualification. The 7 zero-booking CPs get lower lead priority until their first bookings. None removed."),
           ("D. Dormant: lapsed", "Had visits, none in the last 45 days (since 9 Oct)", "Reactivation call, targeted home-locality inventory, 30-day visit incentive"),
           ("D. Dormant: never activated", "Onboarded, zero visits Jun&ndash;Nov", "Activation campaign and app/onboarding refresh; review after 90 days")]
for s, rule, act in seginfo:
    key = s.replace(": ", " - ")
    mem = [c for c in R["cp"] if key in c["segments"]]
    v = sum(c["scheduled"] for c in mem); b = sum(c["bookings"] for c in mem); rg = sum(c["registered"] for c in mem)
    ids = ", ".join(c["cp_id"] for c in sorted(mem, key=lambda c: -c["scheduled"]))
    if len(mem) > 25: ids = f"{len(mem)} CPs, listed in the workbook (CP_Segments)"
    segrows.append([f"<b>{s}</b>", rule, len(mem), f"{v:,}", f"{b} / {rg}", p(b / v) if v else "-", ids, act])
H.append("<h3>Segment framework</h3>")
H.append(tbl(["Segment", "Rule", "CPs", "Visits", "Book. / Reg.", "Visit&rarr;book", "CP IDs", "Strategy"], segrows, [13, 19, 4, 6, 7, 6, 23, 22]))
H.append('<p class="small">A CP can belong to more than one segment (e.g. CP049 and CP113 are both fast closers and hidden high potential). The remaining 109 active CPs are &ldquo;Core / monitor&rdquo;: mostly small samples, re-scored monthly.</p>')
H.append(ins("Seven large CPs have produced no bookings from 443 visits",
    "CP133 (81 visits), CP206 (81), CP213 (79), CP028 (69), CP006 (62), CP235 (40) and CP229 (31) have zero bookings.",
    "Together they account for 16% of all visits and 0 of 133 bookings. Their feedback capture (63&ndash;87%) and no-show rates (15&ndash;39%) are similar to everyone else's, so the gap opens after the visit: only 3 offers from 274 completed visits.",
    "These visits use RM time and site access with no return. The cause is not proven by the data: it may be buyer quality, property match or the CP's selling skill.",
    "Reduce their lead priority, require a budget-fit check on every visit they schedule, and give them a 60-day improvement plan with sales training. Re-assess before any decision to drop them."))
H.append(ins("Dormancy is large: 90 of 240 onboarded CPs (38%) are inactive",
    "52 CPs never scheduled a visit and 38 have lapsed (no visit since 9 October).",
    "Never-activated CPs include 4 aggregators (CP005, team of 22; CP076, team of 10; CP181; CP232) and 12 partners onboarded in 2026. Lapsed CPs had 111 visits and 3 bookings: low historic value.",
    "Onboarding is not turning into activity. The partner base looks 1.6&times; larger than the active network.",
    "Run an activation campaign for the 52, starting with the aggregators because of their team size. Track first-visit date and activation status in the CP master."))
H.append(PB)

# ---------------------------------------------------------------- 5 recommended CPs
H.append("<h2>5. Recommended CP IDs: leaderboard and target list</h2>")
H.append("""<p>The priority score (0&ndash;100) is a percentile blend: 40% shrunk booking rate, 30% expected registrations (registered + 68% of pending), 15% volume and 15% low forfeiture (shrunk). The top 10 below are the CPs to prioritise. Full ranking of 188 active CPs is in the workbook and dashboard.</p>""")
top = sorted([c for c in R["cp"] if c["rank"]], key=lambda c: c["rank"])[:10]
why = {"CP122": "36% booking rate, 3 registered, 0 forfeits, active", "CP205": "Largest producer: 12 bookings, 8 registrations", "CP224": "6 bookings, 5 registered, 90% feedback capture",
       "CP157": "8 bookings from 53 visits, 3 still pending", "CP113": "4 bookings from 9 visits, 2.5-day median close", "CP079": "5 bookings, 3 registered, 92% feedback capture",
       "CP049": "Fast closer (1.5 days), no forfeits", "CP225": "2 bookings from 9 visits, 0% no-show", "CP170": "2 bookings from 8 visits, no forfeits", "CP195": "Aggregator: 2 of 5 visits booked, both registered"}
H.append(tbl(["CP", "Type", "Visits", "Book.", "Reg.", "Forf.", "Pend.", "Visit&rarr;book", "Med. days", "Rank", "Why"], [cprow(c["cp_id"], why.get(c["cp_id"], "")) for c in top], [6, 8, 6, 5, 5, 5, 5, 8, 7, 5, 40]))
acts = [("More inventory exposure + priority leads", "CP205, CP157, CP224, CP079, CP218"),
        ("Better lead allocation (scale up)", "CP122, CP113, CP049, CP225, CP170, CP195, CP187, CP190, CP021"),
        ("Relationship management (fast closers)", "CP049, CP113, CP190, CP195, CP043"),
        ("Sales training + pre-qualification", "CP185, CP054, CP147, CP009, CP151, CP013, CP066, CP150, CP039, CP135, CP145, CP053, CP200, CP161, CP077, CP086"),
        ("Booking-quality review (forfeiture)", "CP115 (3 of 5 forfeited), CP117 (2 of 4), CP226 (2 of 3), CP009 (1 forfeited, 2 pending)"),
        ("Reduced prioritisation (until first bookings)", "CP133, CP206, CP213, CP028, CP006, CP235, CP229"),
        ("Reactivation campaign", "52 never-activated (start with aggregators CP005, CP076, CP181, CP232) and 38 lapsed (start with past bookers CP014, CP096, CP208)")]
H.append("<h3>Action by CP</h3>")
H.append(tbl(["Treatment", "CP IDs"], [[f"<b>{a}</b>", b] for a, b in acts], [30, 70]))
H.append('<p class="small">Caution: C-segment CPs have 5&ndash;15 visits each. Their high rates are promising but unproven. That is why the recommendation is a measured lead increase with a 60-day review, not a wholesale shift.</p>' + PB)

# ---------------------------------------------------------------- 6 funnel
H.append("<h2>6. CRM funnel analysis</h2>")
H.append(img("chart_funnel.png", 600))
fr = R["funnel"]
H.append(tbl(["Stage", "Count", "% of scheduled", "Stage conversion (base)", "Lost at stage"],
    [["Scheduled", "2,710", "100%", "-", "-"], ["Done", "1,759", "64.9%", "64.9% (scheduled)", "951 (726 no-show, 127 gate rejected, 98 cancelled)"],
     ["Revisit", "535", "19.7%", "30.4% (done)", "1,224 single-visit buyers (not a gate)"], ["Offer", "141", "5.2%", "8.0% (done)", "1,618 done visits with no offer"],
     ["Booked", "133", "4.9%", "94.3% (offers)", "8 offers lost, no reason logged"], ["Registered", "71", "2.6%", "68.3% (resolved bookings)", "33 forfeited; 29 pending"]], [12, 9, 11, 22, 46]))
H.append("""<p><b>Where buyers are lost:</b> in absolute terms the biggest loss is <b>completed visits that never get to an offer</b> (1,618, or 92% of completed visits). Next is <b>visits that never happen</b> (951, or 35% of scheduled). Once an offer is made, 94% of buyers book, so negotiation is not the bottleneck. After booking, <b>forfeiture (31.7% of resolved bookings)</b> is the costliest leak per buyer: those buyers had already committed, and their 33 bookings carried &#8377;3,155 lakh of offer value.</p>""")
H.append(img("chart_leakage.png", 660))
H.append(ins("No-shows are driven by the delay between lead and visit",
    "No-show rate rises steadily with the number of days between lead creation and the visit.",
    "Same day 17.8% (117/657), 1&ndash;2 days 21.5%, 3&ndash;5 days 33.6%, 6&ndash;7 days 48.6% (155/319); p&lt;0.001. 992 visits (37%) are scheduled 3 or more days out. Large CPs have a higher no-show rate (29.8% vs 21.1%).",
    "Buyer intent fades quickly. Visits booked a week out are close to a coin toss.",
    "Schedule visits within 48 hours of the lead, with automated confirmations at T-24h and T-2h. Hypothesis to test: some of the no-show gap reflects lower-intent leads that CPs schedule later."))
H.append(ins("Missing feedback marks a dead lead: 0 bookings from 461 visits",
    "Completed visits with no feedback logged never convert.",
    "Feedback captured: 133 bookings from 1,298 visits (10.2%). Not captured: 0 from 461 (p&lt;0.001). At CP level, feedback capture correlates with booking rate (r = 0.34, 55 CPs with 10+ visits).",
    "This is partly reverse causation (RMs log feedback when the buyer is engaged), but it also shows that 26% of visits get no structured follow-up at all.",
    "Do not allow a visit to be closed without feedback. Turn &ldquo;Liked&rdquo;, &ldquo;Thinking&rdquo; and &ldquo;Price high&rdquo; into automatic follow-up tasks."))
H.append(ins("Revisits are where bookings come from",
    "Booking rate rises with every revisit.",
    "No revisit 4.5% (55/1,224); 1 revisit 10.6%; 2 revisits 19.5%; 3 revisits 23.1%. Revisited vs not: 14.6% vs 4.5% (p&lt;0.001). 59% of bookings involved a revisit. CP-level revisit rate vs booking rate: r = 0.52.",
    "Revisits partly reflect buyers who were already interested (selection effect), so not all of the uplift would carry over. Even so, only 30% of buyers are brought back.",
    "Add a revisit workflow: auto-invite within 7 days for positive or undecided feedback, with the RM accountable."))
H.append(ins("Budget fit predicts conversion",
    "Visits where the buyer's budget is below the listing price rarely convert.",
    "Budget &lt; 90% of listed price: 2.3% booked (20/882). 90&ndash;99%: 4.7%. Budget &ge; listed price: 7.0% (84/1,208); p&lt;0.001. A third of all visits (882) are to properties the buyer cannot comfortably afford.",
    "These visits waste site and RM time and lower CP conversion.",
    "Flag a mismatch in the CRM before the visit is confirmed and suggest properties within budget instead."))
H.append(img("chart_forfeit.png", 660))
H.append(ins("Forfeitures concentrate in small tokens and slow-to-book deals",
    "Low tokens and bookings made 11&ndash;30 days after the visit forfeit about twice as often.",
    "Token &lt; &#8377;1 lakh: 44% forfeited (18/41) vs 24% (15/63) at &#8377;1 lakh or more (p = 0.03). Token &lt; 0.5% of price: 48%. Booked 11&ndash;30 days after the visit: 48% (16/33) vs 24% otherwise (p = 0.01). Bookings after &ldquo;Thinking&rdquo; feedback: 54% (7/13; directional, p = 0.07).",
    "A small token signals low commitment. Deals that drag before booking look like buyers who settled reluctantly. Forfeiture reason is not captured, so loan rejection versus change of mind cannot be separated (hypothesis).",
    "Set a minimum token of &#8377;1 lakh or 1% of price, check loan eligibility before the token is taken, and require an RM call within 7 days of booking. Capture forfeiture reason."))
H.append('<p class="small">Not significant and so not used for decisions: CP type (Individual 5.5%, Firm 4.0%, Aggregator 4.9%), app use (4.6% vs 5.2%), city (4.6&ndash;5.4%), and configuration (4BHK lowest at 3.0%, small sample). Being on the CP app does not appear to improve conversion. Month: Oct&ndash;Nov visit cohorts have not finished converting (median 10 days to book, up to 81 days), so their lower rates are not evidence of decline.</p>' + PB)

# ---------------------------------------------------------------- 7 locality & RM
H.append("<h2>7. Locality and Relationship Manager insights</h2>")
H.append(img("chart_rm_locality.png", 660))
loc = sorted(R["locality"], key=lambda l: -l["scheduled"])
H.append(tbl(["Locality", "City", "Visits", "No-show", "Bookings", "Visit&rarr;book", "Reg.", "Forf.", "Forf. % resolved", "Avg token &#8377;", "Avg listed (L)"],
    [[l["group"], l["city"], l["scheduled"], p(l["no_show_rate"]), l["bookings"], p(l["visit_to_booking"]), l["registered"], l["forfeited"], p(l["forfeit_rate_resolved"], 0) if l["forfeit_rate_resolved"] is not None else "-",
      f'{l["avg_token"]:,.0f}', f'{l["avg_listed_price"]:.0f}'] for l in loc], [17, 9, 7, 8, 8, 9, 6, 6, 10, 10, 10]))
H.append(ins("Locality: high demand, weak conversion in Central Noida; forfeiture risk in Golf Course Ext and Crossings Republik",
    "Locality differences in booking rate are modest and mostly within sampling noise. Forfeiture shows bigger, though small-sample, differences.",
    "Central Noida: 230 visits, 2.6% booked (6 bookings; p = 0.09 vs rest, directional). Indirapuram is the best converter at 7.4% (14/190), despite the highest no-show rate (33.7%). Golf Course Ext forfeited 8 of 14 resolved bookings (57%); Crossings Republik 6 of 12 (50%). Greater Noida is the volume leader (351 visits, 21 bookings).",
    "Central Noida demand is not turning into offers, which points to a price or inventory fit issue (hypothesis). Forfeitures in Golf Course Ext are high-value: its average listing is &#8377;131 L.",
    "Central Noida: review asking price against buyer budgets and refresh inventory. Golf Course Ext / Crossings Republik: apply the token and loan gate first. Indirapuram: target no-shows, because conversion after a visit is strong."))
rm = R["rm"]
H.append(tbl(["RM", "Visits", "Done", "No-show", "Bookings", "Visit&rarr;book", "Obs./exp. given CP mix", "Reg.", "Forf.", "Pend.", "Forf. % resolved", "Avg days to book"],
    [[x["group"], x["scheduled"], x["done"], p(x["no_show_rate"]), x["bookings"], p(x["visit_to_booking"]), f'{I["a5"]["oe"][x["group"]]:.2f}&times;', x["registered"], x["forfeited"], x["pending"],
      p(x["forfeit_rate_resolved"], 0), x["avg_days_to_book"]] for x in rm], [10, 7, 7, 8, 8, 9, 12, 6, 6, 6, 10, 11]))
H.append(ins("RM performance gaps hold after adjusting for CP mix",
    "RM-01 and RM-07 convert at about half the rate of their peers.",
    "RM-01 3.0% (9/300) and RM-07 2.9% (10/341), against 5.7% for the other named RMs (p = 0.007; this pair was chosen after looking at the data, so treat it as a strong signal, not proof). Every RM gets 62&ndash;69% of visits from large CPs. Against bookings expected from each RM's CP portfolio, RM-01 delivers 0.59&times; and RM-07 0.69&times;, while RM-02 delivers 1.25&times;. RM-05 and RM-06 have the highest forfeiture (47% each, 7 of 15 resolved). RM-04 has the lowest (9%).",
    "The gap is in RM execution, not lead allocation. Forfeiture control also varies by RM.",
    "Pair RM-01 and RM-07 with RM-02 for 6 weeks (shadowing, follow-up discipline). Review RM-05 and RM-06 bookings for token and loan checks. Assign the 108 unassigned visits, which convert at only 2.8%."))
H.append(PB)

# ---------------------------------------------------------------- 8 key findings
H.append("<h2>8. Key business findings</h2>")
H.append(tbl(["#", "Finding", "Evidence", "So what"], [
    [1, "Volume is with the wrong CPs", "53% of visits from segment A at 1.6% booking; segments E+C book 17.4% and deliver 45% of registrations", "Reallocate leads and inventory; fix qualification for large CPs"],
    [2, "Visits not happening", "35% of visits not completed; no-show rate 18% &rarr; 49% as lead-to-visit delay grows", "48-hour scheduling and confirmation could recover about 170 visits per 6 months"],
    [3, "Follow-up is the conversion engine", "0/461 bookings with no feedback; revisits lift booking rate 4.5% &rarr; 14.6%", "Mandatory feedback plus a revisit workflow"],
    [4, "Weak bookings forfeit", "Token &lt; &#8377;1 L: 44% vs 24% forfeited; booked 11&ndash;30 days after visit: 48%", "Booking-quality gate"],
    [5, "Budget mismatch wastes visits", "Budget &lt; 90% of listing: 2.3% vs 7.0% booking", "Pre-visit budget check"],
    [6, "RM execution varies", "RM-01 0.59&times;, RM-07 0.69&times; of expected bookings", "Targeted coaching"],
    [7, "Partner base is inflated", "90 of 240 CPs dormant; 4 aggregators never active", "Activation campaign and activation tracking"],
    [8, "CRM can't explain drop-off", "No reason fields for no-show, lost offer or forfeiture; no buyer ID", "Add 8 fields and 4 alerts (section 11)"]], [4, 22, 44, 30]))
H.append(PB)

# ---------------------------------------------------------------- 9 dashboard
H.append("<h2>9. Dashboard</h2>")
H.append(f"""<p><b>Interactive dashboard:</b> {DASH}<br><b>Google Sheets dashboard and workbook:</b> {SHEET}</p>
<p>Four pages: (1) Executive overview, (2) Channel partner intelligence, (3) Locality &amp; RM, (4) Funnel &amp; data quality. The filters cover month range, locality, RM, CP type, CP ID and booking status, and every chart and KPI recalculates from the 2,710 cleaned visit records. The Google Sheets version is formula-driven (COUNTIFS on the cleaned data) with dropdown filters. <b>Reconciliation:</b> the dashboard and spreadsheet totals match the analysis script for the full data and for test filters (RM-01: 300 visits, 9 bookings, 3 registered; CP205: 52 / 12 / 8; September: 468 / 30 / 12).</p>""")
for i, n in enumerate(["dashboard_p1.png", "dashboard_p2.png", "dashboard_p3.png", "dashboard_p4.png"]):
    H.append(f'<p class="small"><b>Page {i+1}</b></p>' + img(n, 430))
H.append(PB)

# ---------------------------------------------------------------- 10 action plan
a = I
H.append("<h2>10. Five-point action plan</h2>")
H.append('<p>Impact figures are <b>targets estimated from observed rates in this dataset</b>, over a six-month period comparable to Jun&ndash;Nov 2026. They are not guaranteed results. Each one discounts for selection effects where noted.</p>')
plan = [
 ("1. Pre-visit qualification and 48-hour visit confirmation",
  f"35% of visits are not completed. No-show rises from 18% (same day) to 49% (6&ndash;7 days). 882 visits (33%) are to properties above the buyer's budget, and these book at 2.3%.",
  "No-show 17.8% &rarr; 48.6% by lead-to-visit delay (p&lt;0.001). 992 visits scheduled 3+ days out. Budget-fit booking rate 2.3% vs 7.0%.",
  "Schedule visits within 48 hours of the lead. Send automated WhatsApp/SMS confirmations at T-24h and T-2h, with an RM call if unconfirmed. Hold or re-match any visit where the buyer's budget is under 90% of the listing price.",
  f"Target no-show 26.8% &rarr; about 21%: roughly {a['a1']['extra_done']} more completed visits, giving +{a['a1']['extra_bookings_conservative']:.0f} to +{a['a1']['extra_bookings']:.0f} bookings (assumes 50&ndash;100% of the 7.6% done-to-booking rate). Re-matching half of the budget-short buyers: about +{a['a1']['rematch_extra_bookings']:.0f} bookings.",
  "Sales Ops head (process); RM team leads (execution)",
  "Fields: confirmation_status, confirmed_at, non_completion_reason (picklist), loan_preapproved (Y/N). Rule: warn if visit date is more than 2 days after lead. Block: budget_fit &lt; 0.9 needs an RM override with a reason.",
  "No-show rate; % of visits within 48 h; % confirmed; budget-fit &lt; 0.9 share", "Weeks 0&ndash;4 (alerts in sprint 1)"),
 ("2. Mandatory feedback and a 7-day revisit workflow",
  f"{a['a2']['fb_missing']} completed visits (26%) have no feedback, and 0 of them booked. Only 30% of buyers revisit, although revisiting buyers book 3&times; as often.",
  "0/461 vs 133/1,298 (p&lt;0.001). Revisit vs single visit 14.6% vs 4.5%. CP revisit rate vs booking r = 0.52.",
  "A visit cannot be closed as Done without structured feedback (objection picklist + notes). Liked / Thinking / Price high automatically create an RM follow-up task within 48 h and a revisit invitation within 7 days. Log each revisit as a dated activity.",
  f"Target feedback capture 74% &rarr; 95% and revisit rate 30% &rarr; 40% (about {a['a2']['extra_revisits']} extra revisits). Estimated +{a['a2']['extra_bookings_50pct']:.0f} bookings, crediting only 50% of the observed 10-point uplift because of selection bias. The full uplift would be +{a['a2']['extra_bookings_full']:.0f}.",
  "Head of RM / Sales manager",
  "Mandatory field on status change to Done. Auto-task: follow_up_due (48 h). Revisit activity log (date, outcome). Alert when a task is overdue.",
  "Feedback capture %; revisit rate; follow-up SLA adherence; done-to-booking %", "Weeks 2&ndash;6"),
 ("3. Performance-based CP lead allocation and tiering",
  f"Segment A ({a['a3']['A_cps']} CPs) has {a['a3']['A_visits']:,} visits (53%) at {p(a['a3']['A_rate'])} booking. Segments E+C ({a['a3']['EC_cps']} CPs) book {p(a['a3']['EC_rate'])} of {a['a3']['EC_visits']} visits. Seven CPs: 443 visits, 0 bookings.",
  "Large CPs vs others: 3.8% vs 6.9% (p&lt;0.001). Segment A gets offers on 3.1% of completed visits; E+C on 26%.",
  "Monthly CP scorecard (priority score in the dashboard). E: first look at new inventory and priority leads. C: +5 qualified leads per month each, re-scored after 60 days. A: 2-session sales training (qualification, objection handling) plus a budget-fit gate. The 7 zero-booking CPs move to the back of the lead queue until their first booking. 52 never-activated CPs get an activation drive.",
  f"If segment A closes half its gap to the network rate: about +{a['a3']['extra_bookings_training']:.0f} bookings. Moving 10% of A's lead flow to E/C CPs: +{a['a3']['extra_bookings_realloc']:.0f} or more (conservatively assumes the moved leads convert only at the network average). Planning target: +15 to +25 bookings.",
  "CP Channel / Partnerships head",
  "CP fields: tier, priority_score (auto, monthly), activation_status, first_visit_date, RERA ID (to resolve duplicate names). Lead routing rule by tier. Alert: CP with 20+ visits and 0 offers.",
  "Booking rate by segment; share of visits from E/C CPs; active CPs / onboarded; time to first visit", "Scorecard weeks 1&ndash;3; routing from month 2"),
 ("4. Booking-quality gate to cut forfeiture",
  f"31.7% of resolved bookings forfeit. Tokens under &#8377;1 lakh forfeit {p(a['a4']['low_rate'],0)} vs {p(a['a4']['high_rate'],0)}. Forfeited bookings carried &#8377;{a['a4']['forfeited_value_lakh']:,.0f} lakh of offer value.",
  "Token test p = 0.03. Booked 11&ndash;30 days after visit: 48% forfeited (p = 0.01). &lsquo;Thinking&rsquo; buyers: 54% (directional).",
  "Minimum token of &#8377;1 lakh or 1% of price, whichever is lower. Loan eligibility or pre-approval confirmed before the token is taken. RM check-in call within 7 days of booking. Higher-risk bookings (token below the minimum, booked 11&ndash;30 days after visit, or last feedback &lsquo;Thinking&rsquo;/&lsquo;Loan issue&rsquo;) get the RM manager's attention.",
  f"If low-token bookings forfeit at the &ge; &#8377;1 lakh rate: about {a['a4']['forfeits_avoided']:.0f} fewer forfeitures per six months. Forfeiture 31.7% &rarr; about 24%, which means about +8 registrations. Risk: a higher token may deter some marginal bookings. Monitor booking volume.",
  "Head of Sales + Finance (token policy)",
  "Fields: loan_status, booking_risk_flag (auto), forfeiture_reason (picklist), forfeited_amount. Validation: token &ge; minimum or manager approval.",
  "Forfeiture % of resolved bookings; % of bookings at or above the minimum token; forfeiture reason mix", "Policy weeks 0&ndash;2; fields weeks 2&ndash;4"),
 ("5. Booking-to-registration tracker and RM coaching",
  f"{a['a5']['pending']} bookings (&#8377;{a['a5']['pending_value_lakh']:,.0f} lakh) are in Agreement pending, {a['a5']['pending_over45']} of them for more than 45 days (every registered deal completed within 74 days). RM-01 and RM-07 convert at 0.59&times; and 0.69&times; of their expected rate.",
  "Registered deals took 20&ndash;74 days from booking (average 45). RM gap holds after adjusting for CP mix (p = 0.007). 108 visits had no RM.",
  "Add milestone tracking: agreement date, loan sanction, registry slot. Ageing alerts at 21, 35 and 45 days, escalated to the RM manager. Weekly pipeline review of pending bookings. RM-01 and RM-07 shadow RM-02 for 6 weeks. RM is mandatory on every visit.",
  f"Bring RM-01 and RM-07 to their expected rate: about +{a['a5']['rm_gap_bookings']:.0f} bookings. Close at least 5 of the 7 aged pending bookings (they are already counted as pending). Target 0 unassigned visits.",
  "RM managers; Sales Ops (CRM workflow)",
  "Fields: agreement_date, loan_sanction_date, registry_scheduled_date. Ageing alert. RM mandatory at scheduling (auto-assign by locality roster).",
  "Pending bookings &gt; 45 days; average days from booking to registry; RM-level booking rate and observed/expected ratio", "Weeks 1&ndash;8"),
]
for t, prob, ev, inter, imp, own, crm, kpi, tl in plan:
    H.append(f'<h3>{t}</h3>')
    H.append(tbl(["Element", "Detail"], [["Problem", prob], ["Evidence", ev], ["Intervention", inter], ["Expected impact (estimate)", imp], ["Owner", own],
                                          ["CRM field / alert / mandatory step", crm], ["KPI", kpi], ["Timeline", tl]], [22, 78]))
H.append("""<div class="box"><b>Combined effect (planning range, not additive certainty):</b> about +40 to +55 bookings and about 8 fewer forfeitures per six months, against 133 bookings and 33 forfeitures today. At the current 68% booking-to-registration rate, rising toward about 76% as forfeiture falls, that is roughly <b>100&ndash;110 registrations instead of 71</b>. The actions overlap (for example, better qualification also lifts the large CPs), so the total is deliberately below the sum of the individual estimates.</div>""" + PB)

# ---------------------------------------------------------------- 11 CRM roadmap
H.append("<h2>11. CRM improvements and implementation roadmap</h2>")
H.append(tbl(["CRM change", "Type", "Solves", "Phase"], [
    ["buyer_id (hashed phone) at lead creation; duplicate check", "New field + validation", "Unique buyers, cross-CP duplicates, duplicate rows", "Month 1"],
    ["visit_id unique constraint", "Validation", "60 duplicate rows", "Month 1"],
    ["Locality and RM as dropdowns sourced from masters; RM mandatory", "Data validation", "Case variants; 108 unassigned visits", "Month 1"],
    ["confirmation_status + T-24h / T-2h reminders; non_completion_reason", "Field + automation", "No-shows and their causes", "Month 1"],
    ["Mandatory feedback (objection picklist) before Done", "Mandatory step", "461 visits without feedback", "Month 1"],
    ["Follow-up task (48 h) and revisit activity log", "Workflow", "Low revisit rate", "Month 1&ndash;2"],
    ["offer_date, offer_status, lost_reason", "New fields", "8 lost offers with no trace", "Month 2"],
    ["Token minimum validation; loan_status; booking_risk_flag", "Validation + field", "Low-token forfeiture", "Month 1&ndash;2"],
    ["agreement_date, loan_sanction_date, registry_scheduled_date; ageing alerts", "Fields + alert", "Stale pending bookings", "Month 2"],
    ["forfeiture_reason, forfeited_amount", "New fields", "Unexplained forfeitures", "Month 1"],
    ["CP tier, priority_score, activation_status, first_visit_date, RERA ID", "CP master fields", "Lead routing, dormancy, duplicate names", "Month 2&ndash;3"]], [42, 16, 28, 14]))
H.append("""<p><b>Roadmap.</b> <b>Days 0&ndash;30:</b> data hygiene (unique IDs, dropdowns, RM mandatory), visit confirmation, mandatory feedback, token policy, forfeiture reason. <b>Days 31&ndash;60:</b> follow-up and revisit workflow, booking milestones and ageing alerts, RM coaching, CP scorecard live. <b>Days 61&ndash;90:</b> tier-based lead routing, C-segment 60-day review, activation campaign results, first before/after read on KPIs (no-show, feedback capture, revisit rate, forfeiture) against this baseline.</p>""")

# ---------------------------------------------------------------- 12 final recommendations
H.append("<h2>12. Final management recommendations</h2>")
H.append("""<ol>
<li><b>Manage CPs by conversion, not volume.</b> Back the 5 proven high performers (CP205, CP157, CP224, CP079, CP218) and test 9 hidden-potential CPs with more leads. Put the 23 high-volume, low-conversion CPs on a 60-day improvement plan. Drop none on current evidence.</li>
<li><b>Treat the visit as a perishable asset.</b> Schedule within 48 hours, confirm twice, and qualify on budget before the visit.</li>
<li><b>Make follow-up non-optional.</b> No feedback, no closing the visit. Every positive or undecided buyer gets a revisit invitation within 7 days.</li>
<li><b>Protect bookings.</b> Minimum token, loan check before booking, and ageing alerts until registry.</li>
<li><b>Fix the CRM so the next analysis can answer &ldquo;why&rdquo;, not just &ldquo;where&rdquo;.</b> Add buyer ID, reason codes and milestone dates.</li></ol>
<p><b>Limitations:</b> fictional sample data; no buyer ID; Oct&ndash;Nov cohorts not yet mature; small samples for most CPs and for forfeiture splits; several drivers (revisits, feedback) are partly selection effects. Recommendations are designed to be tested and measured, not assumed.</p>""" + PB)

# ---------------------------------------------------------------- appendix
H.append("<h2>Appendix A. Statistical tests (two-proportion z-test)</h2>")
H.append(tbl(["Comparison", "Metric", "Group 1", "Group 2", "z", "p-value", "Sig. 5%"],
    [[t["test"], t["metric"], f'{t["group1"]} ({p(t["rate1"])})', f'{t["group2"]} ({p(t["rate2"])})', t["z"], f'{t["p_value"]:.4f}', "Yes" if t["significant_5pct"] else "No"] for t in R["analyses"]["significance_tests"]], [33, 12, 15, 15, 6, 9, 7]))
H.append("<h2>Appendix B. Deliverables and reproducibility</h2>")
H.append(tbl(["File", "Contents"], [
    ["CRM_Dashboard.html", "Interactive 4-page dashboard (open in any browser, no install)"],
    ["CRM_Analysis_Workbook.xlsx", "Formula-driven dashboard, CP leaderboard (240 CPs), segments, funnel and driver analysis, locality/RM, data quality log, data dictionary, cleaned visits"],
    ["analysis/engine.py", "Cleaning, metrics, segmentation and significance tests &rarr; results.json"],
    ["analysis/impact.py, charts.py, build_*.py", "Action-plan estimates, report charts, workbook, dashboard and report builders"]], [30, 70]))

html = f'<html><head><meta charset="utf-8"><title>CP Profiling and CRM Funnel - Analysis Report</title><style>{css}</style></head><body>{"".join(H)}</body></html>'
open(os.path.join(OUTD, "report.html"), "w", encoding="utf-8").write(html)
print("report.html written")

"""Static report charts (matplotlib) -> outputs/img/*.png"""
import json, os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); IMG = os.path.join(os.path.dirname(HERE), "outputs", "img")
R = json.load(open(os.path.join(HERE, "results.json"))); I = json.load(open(os.path.join(HERE, "impact.json")))
BLUE, ORANGE, GREY, INK, INK2, NAVY = "#257de0", "#f47230", "#b8bec7", "#191919", "#5f6368", "#13294b"
plt.rcParams.update({"font.family": "Segoe UI", "font.size": 10, "axes.edgecolor": "#c4c9d1", "axes.labelcolor": INK2, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False, "axes.titleweight": "bold", "axes.titlesize": 11,
                     "axes.titlecolor": NAVY, "axes.titlelocation": "left", "figure.dpi": 200})
A = R["analyses"]; T = R["totals"]
def save(fig, n): fig.tight_layout(); fig.savefig(os.path.join(IMG, n), bbox_inches="tight", facecolor="white"); plt.close(fig)
def vb(ax, labels, vals, texts, colors, title, ylabel=None):
    ax.bar(labels, vals, color=colors, width=0.62, zorder=2)
    for i, (v, t) in enumerate(zip(vals, texts)): ax.text(i, v + max(vals) * 0.02, t, ha="center", va="bottom", fontsize=9, color=INK)
    ax.set_title(title); ax.yaxis.set_visible(False); ax.spines["left"].set_visible(False); ax.set_ylim(0, max(vals) * 1.18)
    if ylabel: ax.set_xlabel(ylabel)

# 1 funnel
st = [(f["stage"], f["count"]) for f in R["funnel"]]
fig, ax = plt.subplots(figsize=(8, 3.2))
labels = [s for s, _ in st][::-1] + []; vals = [v for _, v in st][::-1]
ax.barh(labels, vals, color=[NAVY] + [BLUE] * 5, height=0.62, zorder=2)
notes = {"Scheduled": "100%", "Done": "64.9% of scheduled", "Revisit": "30.4% of done", "Offer": "8.0% of done", "Booked": "94.3% of offers", "Registered": "68.3% of resolved bookings"}
for i, (l, v) in enumerate(zip(labels, vals)): ax.text(v + 30, i, f"{v:,}  ({notes[l]})", va="center", fontsize=9, color=INK)
ax.set_xlim(0, 3900); ax.xaxis.set_visible(False); ax.spines["bottom"].set_visible(False)
ax.set_title(f"Funnel: 2,710 scheduled visits produced 133 bookings and 71 registrations (+33 forfeited, 29 pending)")
save(fig, "chart_funnel.png")

# 2 CP scatter
fig, ax = plt.subplots(figsize=(8, 4.2))
act = [c for c in R["cp"] if c["scheduled"]]
def col(c):
    p = c["primary_segment"][:2]; return BLUE if p in ("E.", "C.") else ORANGE if p == "A." else GREY
for grp_, lab in ((GREY, "Other active CPs"), (ORANGE, "A. High volume, low conversion"), (BLUE, "E/C. High performer / hidden potential")):
    xs = [c for c in act if col(c) == grp_]
    ax.scatter([c["scheduled"] for c in xs], [c["visit_to_booking"] * 100 for c in xs], s=34, c=grp_, edgecolors="white", linewidths=0.8, label=lab, zorder=3)
ax.axhline(T["visit_to_booking"] * 100, color="#8a8f98", ls="--", lw=1); ax.text(84, T["visit_to_booking"] * 100 + 0.8, "network 4.9%", ha="right", fontsize=8, color=INK2)
ax.axvline(25, color="#d0d4da", lw=1); ax.text(25.8, 57, "25+ visits = large CP", fontsize=8, color=INK2)
offs = {"CP206": (-8, 10), "CP213": (-38, 12), "CP133": (-50, -12), "CP028": (-4, 10)}
ax.annotate("7 large CPs with 0 bookings from 443 visits:\nCP006, CP028, CP133, CP206, CP213, CP229, CP235", xy=(70, 0.3), xytext=(43, 30), fontsize=7.5, color=INK,
            arrowprops=dict(arrowstyle="-", color="#8a8f98", lw=0.8))
for cid in ["CP205", "CP157", "CP224", "CP079", "CP122", "CP113"]:
    c = next(x for x in act if x["cp_id"] == cid); ax.annotate(cid, (c["scheduled"], c["visit_to_booking"] * 100), xytext=offs.get(cid, (4, 4)), textcoords="offset points", fontsize=7.5, color=INK)
ax.set_xlabel("Scheduled visits (Jun-Nov 2026)"); ax.set_ylabel("Visit-to-booking rate (%)"); ax.grid(axis="y", color="#eef0f3", zorder=0)
ax.legend(frameon=False, fontsize=8, loc="upper right"); ax.set_ylim(-2, 64)
ax.set_title("Volume and conversion are inversely related: the largest CPs convert below the network average")
save(fig, "chart_cp_scatter.png")

# 3 leakage drivers
fig, axs = plt.subplots(1, 3, figsize=(11, 3.3))
lt = A["lead_time_vs_status"]
vb(axs[0], ["Same day", "1-2 d", "3-5 d", "6-7 d"], [g["no_show_rate"] * 100 for g in lt], [f"{g['no_show_rate']:.0%}" for g in lt], [ORANGE] * 4, "No-show rate by days from lead to visit")
rv = A["revisit_vs_conversion"]
vb(axs[1], ["None", "1", "2", "3"], [g["done_to_booking"] * 100 for g in rv], [f"{g['done_to_booking']:.1%}" for g in rv], [GREY, BLUE, BLUE, BLUE], "Booking rate by revisits (done visits)")
fb = sorted(A["feedback_vs_conversion"], key=lambda g: -g["done_to_booking"])
vb(axs[2], [g["group"].replace(" issue", "").replace("Not captured", "Blank") for g in fb], [g["done_to_booking"] * 100 for g in fb], [f"{g['done_to_booking']:.0%}" for g in fb],
   [ORANGE if g["group"] == "Not captured" else BLUE for g in fb], "Booking rate by feedback (done visits)")
axs[2].tick_params(axis="x", labelsize=8, rotation=20)
save(fig, "chart_leakage.png")

# 4 forfeiture drivers
fig, axs = plt.subplots(1, 3, figsize=(11, 3.3))
tk = sorted(A["token_vs_outcome"], key=lambda g: int(g["group"]))
vb(axs[0], ["Rs 25k", "Rs 50k", "Rs 1L", "Rs 2L"], [g["forfeit_rate_resolved"] * 100 for g in tk], [f"{g['forfeit_rate_resolved']:.0%} ({g['forfeited']}/{g['forfeited']+g['registered']})" for g in tk],
   [ORANGE, ORANGE, BLUE, BLUE], "Forfeiture rate by token (resolved bookings)")
dtb = A["days_to_book_vs_outcome"]
vb(axs[1], ["1-3 d", "4-10 d", "11-30 d", "31+ d"], [g["forfeit_rate_resolved"] * 100 for g in dtb], [f"{g['forfeit_rate_resolved']:.0%} ({g['forfeited']}/{g['forfeited']+g['registered']})" for g in dtb],
   [BLUE, BLUE, ORANGE, BLUE], "Forfeiture rate by days visit to booking")
bf = A["budget_fit_vs_conversion"]; order = ["<0.90 (budget below listing)", "0.90-1.00", ">=1.00 (budget covers listing)"]
bfo = [next(g for g in bf if g["group"] == o) for o in order]
vb(axs[2], ["< 0.90", "0.90-0.99", ">= 1.00"], [g["visit_to_booking"] * 100 for g in bfo], [f"{g['visit_to_booking']:.1%}" for g in bfo], [ORANGE, BLUE, BLUE], "Booking rate by budget / listed price")
save(fig, "chart_forfeit.png")

# 5 RM observed vs expected + locality
fig, axs = plt.subplots(1, 2, figsize=(11, 3.4))
oe = I["a5"]["oe"]; ks = sorted([k for k in oe if k != "Unassigned"], key=lambda k: oe[k])
axs[0].barh(ks, [oe[k] for k in ks], color=[ORANGE if oe[k] < 0.8 else BLUE for k in ks], height=0.6, zorder=2)
axs[0].axvline(1, color="#8a8f98", ls="--", lw=1)
for i, k in enumerate(ks): axs[0].text(oe[k] + 0.02, i, f"{oe[k]:.2f}x  ({I['a5']['observed'][k]} vs {I['a5']['expected'][k]:.0f} exp.)", va="center", fontsize=8.5)
axs[0].set_xlim(0, 1.75); axs[0].xaxis.set_visible(False); axs[0].spines["bottom"].set_visible(False)
axs[0].set_title("RM bookings: observed / expected given CP mix")
loc = sorted(R["locality"], key=lambda l: l["visit_to_booking"])
axs[1].barh([l["group"] for l in loc], [l["visit_to_booking"] * 100 for l in loc], color=BLUE, height=0.6, zorder=2)
axs[1].axvline(T["visit_to_booking"] * 100, color="#8a8f98", ls="--", lw=1)
for i, l in enumerate(loc): axs[1].text(l["visit_to_booking"] * 100 + 0.1, i, f"{l['visit_to_booking']:.1%} ({l['bookings']}/{l['scheduled']})", va="center", fontsize=8.5)
axs[1].set_xlim(0, 10.5); axs[1].xaxis.set_visible(False); axs[1].spines["bottom"].set_visible(False)
axs[1].set_title("Visit-to-booking rate by locality (dashed = network)")
save(fig, "chart_rm_locality.png")
print("charts ok")

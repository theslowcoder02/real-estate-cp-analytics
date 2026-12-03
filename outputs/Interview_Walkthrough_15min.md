# 15-minute interview walkthrough

**Structure:** 1 min context → 2 min data quality → 4 min CP profiling → 3 min funnel → 1 min locality/RM → 3 min action plan → 1 min close. Keep the dashboard open on page 1 and click through as you talk.

---

### 0:00–1:00 · Context and headline (Dashboard, page 1)
- "Over six months, 2,710 scheduled visits produced 133 bookings and 71 registrations. That's 2.6% from visit to registration, and 1 in 3 resolved bookings was forfeited."
- "My headline is that this is mostly a **focus problem, not a demand problem**. Volume sits with the CPs who convert worst, and follow-up after the visit is inconsistent."

### 1:00–3:00 · Data quality: show you can be trusted with messy data (page 4, bottom)
- I removed 60 exact duplicate rows. Two of them were bookings, so leaving them in would have overstated bookings.
- I mapped 11 localities that had been typed in upper case back to the Properties master. Without that, there would be 22 locality labels instead of 11.
- 108 visits had no RM. I kept them as "Unassigned" rather than guessing an RM.
- 461 completed visits had no feedback. I labelled them "Not captured", **not** negative feedback.
- There is no buyer ID, so every metric is per visit opportunity. I say this up front.
- Registration and forfeiture rates use **resolved** bookings (104), because 29 bookings are still pending.

### 3:00–7:00 · CP profiling, the 30% section (page 2)
1. **Point at the scatter plot.** CP volume is bimodal: 157 CPs have 1–15 visits and 31 have 25–81. I set "large" at 25 because that's where the data naturally splits, not at an arbitrary percentile.
2. **Large CPs** carry 65% of visits but book 3.8% of them, against 6.9% for everyone else (p < 0.001). The 23 CPs in segment A get an offer on only 3.1% of completed visits; the top CPs get one on 26%. So their problem is **fit after the visit**, not only no-shows.
3. **Seven CPs made 443 visits with zero bookings:** CP133, CP206, CP213, CP028, CP006, CP235, CP229. I recommend lowering their lead priority and putting them on a 60-day plan, not dropping them.
4. **Who to back:**
   - E (proven at scale): CP205, CP157, CP224, CP079, CP218.
   - C (hidden potential): CP122, CP113, CP049, CP225, CP170, CP195, CP187, CP190, CP021.
   - The top 14 CPs book 17.4% of visits and deliver 45% of registrations.
5. **Small samples:** "A CP with 1 visit and 1 booking shows 100%. I shrink every CP's rate toward the 4.9% network average (k = 20), so small CPs can't top the leaderboard on luck."
6. **Dormancy:** 90 of 240 CPs are inactive, including 4 aggregators that have never been activated (CP005 has a 22-person team).

### 7:00–10:00 · Funnel (page 1 funnel, then page 4)
- **Biggest absolute loss:** 1,618 completed visits never reach an offer. Next, 951 scheduled visits never happen.
- **No-shows** rise from 18% on the same day as the lead to 49% at 6–7 days. Make the point that time kills intent.
- **Feedback:** 0 bookings from 461 visits with no feedback. Address causation yourself: "Partly reverse causation, because RMs log feedback when buyers are engaged. But it still means a quarter of visits get no structured follow-up."
- **Revisits:** booking rate is 4.5% after one visit and 14.6% with a revisit, yet only 30% of buyers are brought back. "I only credit 50% of that uplift in my impact estimate because of selection bias."
- **Forfeiture:** tokens under ₹1 lakh forfeit 44% vs 24% (p = 0.03). Bookings made 11–30 days after the visit forfeit 48%.

### 10:00–11:00 · Locality and RM (page 3)
- RM-01 and RM-07 deliver 0.59x and 0.69x the bookings expected from their CP mix. Every RM handles the same share of large-CP visits, so this is an execution gap, not an allocation one.
- Locality differences are mostly noise. Central Noida (2.6%) is directional only, at p = 0.09. Be upfront about that.

### 11:00–14:00 · Five actions, owners and CRM changes
| # | Action | Target (estimate) | CRM change |
|---|---|---|---|
| 1 | 48-hour scheduling, T-24h/T-2h confirmation, budget-fit check | No-show 26.8% → ~21%; +6–13 bookings, plus ~11 from re-matching budget-short buyers | confirmation_status, non_completion_reason, budget-fit warning |
| 2 | Mandatory feedback, 7-day revisit workflow | Feedback 74% → 95%; revisit rate 30% → 40%; +8 bookings | Mandatory field on Done; follow-up task; revisit log |
| 3 | Performance-based CP lead allocation | Segment A closes half its gap: +15–25 bookings | CP tier, priority_score, activation_status |
| 4 | Booking-quality gate: min token ₹1L or 1% of price, loan check | Forfeiture 31.7% → ~24%; ~8 fewer forfeits | loan_status, forfeiture_reason, token validation |
| 5 | Booking-to-registry tracker, RM coaching | +~11 bookings; clear the 7 bookings pending > 45 days | agreement/loan/registry dates, ageing alerts |

- **Combined planning range:** about +40–55 bookings per six months, taking registrations from 71 to roughly 100–110. "I discounted for overlap, so this is less than the sum of the five estimates."

### 14:00–15:00 · Close
- "If I had one more week, I'd add buyer IDs and reason codes. Then we'd know **why** buyers drop out, not just **where**."
- "Everything is reproducible: one Python script produces every number, and the dashboard and spreadsheet reconcile to it."

---
### Likely questions: be ready
- **Why 45 days for dormancy?** The median time from visit to booking is 10 days and the 75th percentile is about 21. A partner with no visit for 45 days has dropped out of the normal deal cycle.
- **Why not judge CPs on conversion %?** Most CPs have fewer than 10 visits, so I use shrinkage plus a minimum of 2 bookings.
- **Are October–November conversion rates falling?** No. Those cohorts are immature: bookings arrive up to 81 days after the visit.
- **Is "Gate rejected" a CP problem?** It accounts for 127 visits (4.7%) and runs at 3–8% in every locality, highest in New Gurgaon at 8.3%. It is not concentrated in the large CPs (4.1%). There's no reason field, so the cause is unknown; I recommend adding one.
- **What would you not do?** Drop the low-converting CPs now. The data can't show whether the cause is the CP, the buyer or the inventory.

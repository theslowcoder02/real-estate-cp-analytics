"""Builds outputs/CRM_Dashboard.html - a self-contained interactive dashboard (no external libraries).
All metrics are recomputed in the browser from the cleaned visit rows, so every figure reconciles with visits_clean.json."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "outputs", "CRM_Dashboard.html")
R = json.load(open(os.path.join(HERE, "results.json")))
V = json.load(open(os.path.join(HERE, "visits_clean.json")))
code = {"Done": "D", "No-show": "N", "Gate rejected": "G", "Cancelled": "C"}
bs = {"Registered": "R", "Forfeited": "F", "Agreement pending": "P", None: ""}
rows = [[r["visit_id"], r["visit_scheduled_on"], r["cp_id"], r["locality"], r["rm"], code[r["visit_status"]], r["revisit_count"],
         r["feedback"] or "", 1 if r["is_offer"] else 0, 1 if r["is_booked"] else 0, bs[r["booking_status"]],
         int(r["token_amount"]) if r["token_amount"] else 0, r["days_to_book"] if r["days_to_book"] is not None else -1,
         r["days_book_to_reg"] if r["days_book_to_reg"] is not None else -1, r["lead_to_visit_days"], r["budget_fit"],
         r["offer_price_lakh"] or 0, r["cp_type"]] for r in V]
cps = {c["cp_id"]: dict(seg=c["primary_segment"], segs=c["segments"], act=c["recommended_action"], type=c["cp_type"],
                        name=c["cp_name"], tier=c["volume_tier"], rank=c["rank"], score=c["priority_score"], app=c["app_user"],
                        last=c["last_visit"], dsl=c["days_since_last_visit"], onb=c["onboarded_on"], home=c["home_locality"])
       for c in R["cp"]}
meta = dict(dup_removed=R["meta"]["raw_visits"] - R["meta"]["clean_visits"], raw=R["meta"]["raw_visits"], end=R["meta"]["data_end"],
            extract=R["meta"]["extract_date"], k=R["meta"]["shrinkage_k"], th=R["thresholds"], dq=R["dq"],
            tests=R["analyses"]["significance_tests"], loc_case=next(d["records"] for d in R["dq"] if d["column"] == "locality"))
DATA = json.dumps(dict(rows=rows, cps=cps, meta=meta), separators=(",", ":"))

HTML = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>CP & CRM Funnel Dashboard - Resale Brokerage, Delhi NCR</title>
<style>
:root{--bg:#f5f6f8;--surface:#fff;--ink:#191919;--ink2:#5f6368;--ink3:#8a8f98;--line:#e3e5e9;--grid:#eef0f3;
--s1:#257de0;--s1l:#cce3fd;--s2:#f47230;--s3:#00b894;--muted:#c4c9d1;--crit:#dc3c3d;--good:#0a8a1f;--navy:#13294b}
*{box-sizing:border-box}body{margin:0;font:13px/1.45 "Segoe UI",system-ui,-apple-system,Roboto,Arial,sans-serif;background:var(--bg);color:var(--ink)}
header{background:var(--navy);color:#fff;padding:14px 24px;display:flex;align-items:baseline;gap:16px;flex-wrap:wrap}
header h1{font-size:18px;margin:0;font-weight:600}header .sub{color:#b9c4d6;font-size:12px}
nav{display:flex;gap:2px;background:var(--navy);padding:0 18px}nav button{background:none;border:0;color:#b9c4d6;padding:10px 14px;font:600 13px inherit;cursor:pointer;border-bottom:3px solid transparent}
nav button.on{color:#fff;border-bottom-color:#6aabf1}
.filters{position:sticky;top:0;z-index:5;background:var(--surface);border-bottom:1px solid var(--line);padding:10px 24px;display:flex;gap:14px;flex-wrap:wrap;align-items:flex-end}
.filters label{display:flex;flex-direction:column;font-size:11px;color:var(--ink2);gap:3px;font-weight:600;text-transform:uppercase;letter-spacing:.3px}
.filters select,.filters input{font:13px inherit;padding:5px 8px;border:1px solid var(--line);border-radius:6px;background:#fff;min-width:120px}
.filters button{font:600 12px inherit;padding:7px 12px;border:1px solid var(--line);border-radius:6px;background:#fff;cursor:pointer}
.chip{font-size:12px;color:var(--ink2);margin-left:auto}
main{padding:18px 24px 40px;max-width:1500px;margin:0 auto}.page{display:none}.page.on{display:block}
.grid{display:grid;gap:14px}.g2{grid-template-columns:1fr 1fr}.g3{grid-template-columns:repeat(3,1fr)}.g21{grid-template-columns:2fr 1fr}.g12{grid-template-columns:1fr 2fr}
@media(max-width:1000px){.g2,.g3,.g21,.g12{grid-template-columns:1fr}}
.card{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:14px 16px;min-width:0}
.card h3{margin:0 0 2px;font-size:14px;font-weight:600}.card .note{color:var(--ink2);font-size:12px;margin:0 0 10px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(128px,1fr));gap:12px;margin-bottom:14px}
.kpi{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:12px 14px}
.kpi .l{font-size:11px;color:var(--ink2);text-transform:uppercase;letter-spacing:.3px;font-weight:600}.kpi .v{font-size:24px;font-weight:600;margin-top:2px}
.kpi .d{font-size:12px;color:var(--ink2)}
table{border-collapse:collapse;width:100%;font-size:12px}th{text-align:left;color:var(--ink2);font-weight:600;border-bottom:1px solid var(--line);padding:6px 6px;position:sticky;top:0;background:#fff;cursor:pointer;white-space:nowrap}
td{padding:5px 6px;border-bottom:1px solid var(--grid);white-space:nowrap}td.n,th.n{text-align:right;font-variant-numeric:tabular-nums}
tr:hover td{background:#f7f9fc}.scroll{max-height:440px;overflow:auto}
.tag{display:inline-block;padding:1px 7px;border-radius:10px;font-size:11px;font-weight:600;background:#eef0f3;color:#333}
.tag.E{background:#dcebfd;color:#0f4a96}.tag.C{background:#d8f5ee;color:#00664f}.tag.B{background:#e6e1fb;color:#3f2a9c}.tag.A{background:#fde4d6;color:#9a3a0c}.tag.D{background:#eceff3;color:#4b5563}.tag.F{background:#fbe0e0;color:#9b1c1c}
.ins{margin:0;padding-left:18px}.ins li{margin:0 0 8px}.ins b{color:var(--navy)}
svg text{font-family:inherit}.axis{fill:var(--ink2);font-size:11px}.lbl{fill:var(--ink);font-size:11px}
#tip{position:fixed;pointer-events:none;background:#191919;color:#fff;padding:7px 9px;border-radius:6px;font-size:12px;line-height:1.4;opacity:0;transition:opacity .1s;z-index:20;max-width:300px}
.legend{display:flex;gap:14px;flex-wrap:wrap;font-size:12px;color:var(--ink2);margin:0 0 6px}.legend i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:5px;vertical-align:-1px}
.segbox{border-left:4px solid var(--s1);padding:6px 10px;margin-bottom:8px;background:#fafbfc;border-radius:4px}.segbox b{font-size:13px}.segbox .ids{font-size:12px;color:var(--ink2);word-break:break-word}
.warn{color:#9a3a0c}.foot{color:var(--ink3);font-size:11px;margin-top:18px}
</style></head><body>
<header><h1>Channel Partner & CRM Funnel Dashboard</h1><span class="sub">Resale brokerage, Delhi NCR &middot; visits 1 Jun &ndash; 23 Nov 2026 &middot; outcomes as of 30 Nov 2026 &middot; cleaned data (60 exact duplicate rows removed)</span></header>
<nav id="nav"><button data-p="p1" class="on">1 &middot; Executive overview</button><button data-p="p2">2 &middot; Channel partner intelligence</button><button data-p="p3">3 &middot; Locality & RM</button><button data-p="p4">4 &middot; Funnel & data quality</button></nav>
<div class="filters">
<label>From month<select id="fFrom"></select></label><label>To month<select id="fTo"></select></label>
<label>Locality<select id="fLoc"></select></label><label>RM<select id="fRm"></select></label>
<label>CP type<select id="fType"></select></label><label>CP ID<input id="fCp" list="cpl" placeholder="All CPs"><datalist id="cpl"></datalist></label>
<label>Booking status<select id="fBs"><option value="">All visits</option><option value="B">Booked (any)</option><option value="R">Registered</option><option value="F">Forfeited</option><option value="P">Agreement pending</option><option value="N">Not booked</option></select></label>
<button id="reset">Reset filters</button><span class="chip" id="chip"></span></div>
<main>
<section class="page on" id="p1">
<div class="kpis" id="kpis"></div>
<div class="grid g21"><div class="card"><h3>Conversion funnel</h3><p class="note">Opportunities reaching each stage. Revisit is optional: buyers can make an offer without revisiting, so offer % uses completed visits as base.</p><div id="funnel"></div></div>
<div class="card"><h3>Key findings</h3><p class="note">Full period, all CPs. Test results in the report appendix.</p><ul class="ins">
<li><b>35% of scheduled visits never happen.</b> No-shows rise from 18% when the visit is set the same day as the lead to 49% at 6&ndash;7 days.</li>
<li><b>Big CPs convert worst.</b> 31 CPs with 25+ visits bring 65% of visits but book 3.8% of them, against 6.9% for everyone else. 7 of them made 0 bookings from 443 visits.</li>
<li><b>No feedback, no booking.</b> 461 completed visits (26%) have no feedback logged and 0 of them booked.</li>
<li><b>Revisits are where deals come from.</b> Booking rate is 4.5% after one visit and 14.6% when the buyer revisits, but only 30% of buyers are brought back.</li>
<li><b>Small tokens forfeit more.</b> Tokens under &#8377;1 lakh forfeit 44% of resolved bookings; tokens of &#8377;1 lakh or more forfeit 24%.</li></ul></div></div>
<div class="grid g2" style="margin-top:14px"><div class="card"><h3>Scheduled visits by month</h3><p class="note">Visit volume (bars).</p><div id="mVol"></div></div>
<div class="card"><h3>Visit-to-booking rate by month</h3><p class="note">Oct&ndash;Nov visits have had less time to convert, so their rates will rise as late bookings arrive.</p><div id="mRate"></div></div></div>
</section>

<section class="page" id="p2">
<div class="grid g12"><div class="card"><h3>CP segments</h3><p class="note">Segments use the full period. Thresholds are listed below. A CP can be in more than one segment; the primary one is shown.</p><div id="segs"></div></div>
<div class="card"><h3>Visit volume vs visit-to-booking rate (active CPs in filter)</h3><p class="note">Each dot is a CP. Dashed line = network average. CPs at the right but low down are high-volume and low-conversion.</p><div class="legend" id="scLeg"></div><div id="scatter"></div></div></div>
<div class="card" style="margin-top:14px"><h3>CP leaderboard</h3><p class="note">Priority score (0&ndash;100), weighted as 40% small-sample-adjusted booking rate, 30% expected registrations, 15% volume and 15% low forfeiture, each scored as a percentile among active CPs. The adjusted rate shrinks small samples toward the network average (k = 20 visits). Metrics follow the filters; rank and segment use the full period. Click a column to sort.</p>
<div class="scroll"><table id="lb"></table></div></div>
<div class="grid g2" style="margin-top:14px"><div class="card"><h3>Forfeitures by CP</h3><p class="note">CPs with at least one forfeited booking.</p><div id="cpForf"></div></div>
<div class="card"><h3>Dormant CPs</h3><p class="note">No visit in the last 45 days of data (lapsed), or no visit at all since onboarding (never activated).</p><div class="scroll" style="max-height:300px"><table id="dorm"></table></div></div></div>
</section>

<section class="page" id="p3">
<div class="grid g2"><div class="card"><h3>Visit-to-booking rate by locality</h3><p class="note">Bar = booking rate. Label = bookings / scheduled visits. Dashed line = network average.</p><div id="locRate"></div></div>
<div class="card"><h3>Booking outcomes by locality</h3><div class="legend"><span><i style="background:var(--s1)"></i>Registered</span><span><i style="background:var(--s2)"></i>Forfeited</span><span><i style="background:var(--s3)"></i>Agreement pending</span></div><div id="locOut"></div></div></div>
<div class="grid g2" style="margin-top:14px"><div class="card"><h3>Visit-to-booking rate by Relationship Manager</h3><p class="note">Every RM handles the same CP mix (about 65% of visits from large CPs), so CP allocation doesn't explain the gaps.</p><div id="rmRate"></div></div>
<div class="card"><h3>Booking outcomes by RM</h3><div class="legend"><span><i style="background:var(--s1)"></i>Registered</span><span><i style="background:var(--s2)"></i>Forfeited</span><span><i style="background:var(--s3)"></i>Agreement pending</span></div><div id="rmOut"></div></div></div>
<div class="grid g2" style="margin-top:14px"><div class="card"><h3>Locality table</h3><div class="scroll"><table id="locT"></table></div></div><div class="card"><h3>RM table</h3><div class="scroll"><table id="rmT"></table></div></div></div>
</section>

<section class="page" id="p4">
<div class="grid g2"><div class="card"><h3>Stage-to-stage conversion and leakage</h3><p class="note">Where opportunities are lost. The biggest absolute losses are visits that don't happen and completed visits with no follow-up.</p><div class="scroll"><table id="stageT"></table></div></div>
<div class="card"><h3>No-show rate by days between lead and visit</h3><p class="note">The longer the gap between lead and visit, the more buyers don't turn up.</p><div id="ltNs"></div></div></div>
<div class="grid g3" style="margin-top:14px"><div class="card"><h3>Booking rate by number of revisits</h3><p class="note">Completed visits only.</p><div id="revB"></div></div>
<div class="card"><h3>Booking rate by feedback</h3><p class="note">Completed visits. "Not captured" = feedback field blank.</p><div id="fbB"></div></div>
<div class="card"><h3>Forfeiture rate by token amount</h3><p class="note">Resolved bookings only (registered + forfeited).</p><div id="tokF"></div></div></div>
<div class="grid g3" style="margin-top:14px"><div class="card"><h3>Forfeiture rate by days from visit to booking</h3><p class="note">Resolved bookings.</p><div id="dtbF"></div></div>
<div class="card"><h3>Booking rate by budget fit</h3><p class="note">Buyer budget &divide; listed price.</p><div id="bfB"></div></div>
<div class="card"><h3>Missing-data indicators</h3><p class="note">For the current filter.</p><div id="dqI"></div></div></div>
<div class="card" style="margin-top:14px"><h3>Data quality log (full dataset)</h3><div class="scroll"><table id="dqT"></table></div></div>
</section>
<p class="foot">Definitions: Scheduled = all visit records after removing duplicates. Done = visit_status "Done". Revisit = revisit_count &ge; 1. Offer = offer price recorded. Booked = booking date recorded. Registration rate and forfeiture rate use resolved bookings (registered + forfeited) as the base; "Agreement pending" bookings are excluded until they resolve. Days to book = visit date to booking date. There is no buyer ID, so the unit is one visit opportunity, not one unique buyer.</p>
</main><div id="tip"></div>
<script>
const D=__DATA__;
const F={id:0,d:1,cp:2,loc:3,rm:4,st:5,rv:6,fb:7,off:8,bk:9,bs:10,tok:11,dtb:12,b2r:13,lt:14,bf:15,offp:16,cpt:17};
const $=s=>document.querySelector(s),pct=(a,b,dp=1)=>b?(100*a/b).toFixed(dp)+'%':'–',fmt=n=>n.toLocaleString('en-IN');
const months=[...new Set(D.rows.map(r=>r[F.d].slice(0,7)))].sort();
const mName=m=>new Date(m+'-01T00:00:00').toLocaleString('en-GB',{month:'short',year:'2-digit'});
function opts(el,vals,all){el.innerHTML=(all?`<option value="">${all}</option>`:'')+vals.map(v=>`<option value="${v}">${v}</option>`).join('')}
opts($('#fFrom'),months);opts($('#fTo'),months);$('#fTo').value=months[months.length-1];
opts($('#fLoc'),[...new Set(D.rows.map(r=>r[F.loc]))].sort(),'All localities');opts($('#fRm'),[...new Set(D.rows.map(r=>r[F.rm]))].sort(),'All RMs');
opts($('#fType'),['Individual','Firm','Aggregator'],'All types');$('#cpl').innerHTML=Object.keys(D.cps).sort().map(c=>`<option value="${c}">`).join('');
const tip=$('#tip');function showTip(e,h){tip.innerHTML=h;tip.style.opacity=1;tip.style.left=Math.min(e.clientX+14,innerWidth-310)+'px';tip.style.top=(e.clientY+14)+'px'}function hideTip(){tip.style.opacity=0}
document.addEventListener('mousemove',e=>{const t=e.target.closest('[data-tip]');t?showTip(e,t.dataset.tip):hideTip()});
function filtered(){const a=$('#fFrom').value,b=$('#fTo').value,l=$('#fLoc').value,rm=$('#fRm').value,ty=$('#fType').value,cp=$('#fCp').value.trim().toUpperCase(),bs=$('#fBs').value;
 return D.rows.filter(r=>{const m=r[F.d].slice(0,7);if(m<a||m>b)return false;if(l&&r[F.loc]!==l)return false;if(rm&&r[F.rm]!==rm)return false;if(ty&&r[F.cpt]!==ty)return false;if(cp&&r[F.cp]!==cp)return false;
 if(bs==='B'&&!r[F.bk])return false;if(bs==='N'&&r[F.bk])return false;if('RFP'.includes(bs)&&bs&&r[F.bs]!==bs)return false;return true})}
function S(rows){const s={n:rows.length,done:0,ns:0,gr:0,cn:0,rv:0,off:0,bk:0,R:0,Fo:0,P:0,tok:[],dtb:[],b2r:[],fbm:0,val:0};
 for(const r of rows){const st=r[F.st];if(st==='D'){s.done++;if(r[F.rv]>0)s.rv++;if(!r[F.fb])s.fbm++}else if(st==='N')s.ns++;else if(st==='G')s.gr++;else s.cn++;
 if(r[F.off])s.off++;if(r[F.bk]){s.bk++;s.tok.push(r[F.tok]);s.dtb.push(r[F.dtb]);s.val+=r[F.offp]}if(r[F.bs]==='R'){s.R++;s.b2r.push(r[F.b2r])}if(r[F.bs]==='F')s.Fo++;if(r[F.bs]==='P')s.P++}
 s.res=s.R+s.Fo;return s}
const mean=a=>a.length?a.reduce((x,y)=>x+y,0)/a.length:null,median=a=>{if(!a.length)return null;const b=[...a].sort((x,y)=>x-y),m=b.length>>1;return b.length%2?b[m]:(b[m-1]+b[m])/2};
function group(rows,key){const g=new Map();for(const r of rows){const k=typeof key==='function'?key(r):r[key];if(!g.has(k))g.set(k,[]);g.get(k).push(r)}return g}
const NET=S(D.rows),NETB=NET.bk/NET.n;
// ---------- chart primitives (SVG) ----------
function hbar(el,data,o={}){const W=el.clientWidth||520,lw=o.lw||130,rh=o.rh||24,H=data.length*rh+24,max=o.max||Math.max(...data.map(d=>d.v),1e-9)*1.12,x=v=>lw+(W-lw-(o.rp||70))*v/max;
 let s=`<svg width="${W}" height="${H}" role="img">`;
 if(o.ref!=null)s+=`<line x1="${x(o.ref)}" x2="${x(o.ref)}" y1="0" y2="${H-18}" stroke="#8a8f98" stroke-dasharray="4 3"/><text class="axis" x="${x(o.ref)+3}" y="${H-6}">${o.refl||''}</text>`;
 data.forEach((d,i)=>{const y=i*rh+4,w=Math.max(x(d.v)-lw,d.v>0?2:0);s+=`<g data-tip="${d.tip||''}"><rect x="0" y="${y-2}" width="${W}" height="${rh}" fill="transparent"/><text class="lbl" x="${lw-8}" y="${y+rh/2+1}" text-anchor="end">${d.l}</text>
 <rect x="${lw}" y="${y+3}" width="${w}" height="${rh-9}" rx="3" fill="${d.c||'var(--s1)'}"/><text class="lbl" x="${lw+w+5}" y="${y+rh/2+1}">${d.t}</text></g>`});
 el.innerHTML=s+'</svg>'}
function stack(el,data,o={}){const W=el.clientWidth||520,lw=o.lw||130,rh=24,H=data.length*rh+8,max=Math.max(...data.map(d=>d.parts.reduce((a,p)=>a+p.v,0)),1)*1.08,sc=v=>(W-lw-40)*v/max;
 let s=`<svg width="${W}" height="${H}">`;data.forEach((d,i)=>{const y=i*rh+4;let x0=lw;s+=`<text class="lbl" x="${lw-8}" y="${y+rh/2+1}" text-anchor="end">${d.l}</text>`;
 d.parts.forEach(p=>{if(!p.v)return;const w=sc(p.v);s+=`<rect data-tip="${d.l}: ${p.n} ${p.v}" x="${x0}" y="${y+3}" width="${Math.max(w-2,1)}" height="${rh-9}" rx="2" fill="${p.c}"/>`;x0+=w});
 s+=`<text class="lbl" x="${x0+4}" y="${y+rh/2+1}">${d.parts.reduce((a,p)=>a+p.v,0)}</text>`});el.innerHTML=s+'</svg>'}
function vbar(el,data,o={}){const W=el.clientWidth||520,H=o.h||200,pb=28,pt=18,max=Math.max(...data.map(d=>d.v),1e-9)*1.15,bw=(W-20)/data.length;
 let s=`<svg width="${W}" height="${H}"><line x1="10" x2="${W-10}" y1="${H-pb}" y2="${H-pb}" stroke="#c4c9d1"/>`;
 data.forEach((d,i)=>{const h=(H-pb-pt)*d.v/max,x=10+i*bw+bw*.2,w=bw*.6;s+=`<g data-tip="${d.tip||''}"><rect x="${10+i*bw}" y="0" width="${bw}" height="${H}" fill="transparent"/><rect x="${x}" y="${H-pb-h}" width="${w}" height="${h}" rx="3" fill="${d.c||'var(--s1)'}"/>
 <text class="lbl" x="${x+w/2}" y="${H-pb-h-5}" text-anchor="middle">${d.t}</text><text class="axis" x="${x+w/2}" y="${H-10}" text-anchor="middle">${d.l}</text></g>`});el.innerHTML=s+'</svg>'}
// ---------- render ----------
function render(){const rows=filtered(),s=S(rows);
 $('#chip').textContent=`${fmt(rows.length)} of ${fmt(D.rows.length)} visit records in view`;
 const k=[['Scheduled visits',fmt(s.n),'all records'],['Completed visits',fmt(s.done),pct(s.done,s.n)+' completion'],['No-show rate',pct(s.ns,s.n),fmt(s.ns)+' no-shows'],
 ['Visit → booking',pct(s.bk,s.n,2),pct(s.done?s.bk:0,s.done)+' of completed'],['Bookings',fmt(s.bk),'₹'+fmt(Math.round(s.val))+' L offer value'],['Registrations',fmt(s.R),pct(s.R,s.n,2)+' of scheduled'],
 ['Forfeited',fmt(s.Fo),pct(s.Fo,s.res)+' of resolved'],['Agreement pending',fmt(s.P),'unresolved bookings'],['Avg days visit → booking',s.dtb.length?mean(s.dtb).toFixed(1):'–','median '+(median(s.dtb)??'–')],
 ['Avg days booking → registry',s.b2r.length?mean(s.b2r).toFixed(1):'–','registered deals']];
 $('#kpis').innerHTML=k.map(x=>`<div class="kpi"><div class="l">${x[0]}</div><div class="v">${x[1]}</div><div class="d">${x[2]}</div></div>`).join('');
 const st=[['Scheduled',s.n,null],['Done',s.done,s.n],['Revisit',s.rv,s.done],['Offer',s.off,s.done],['Booked',s.bk,s.off],['Registered',s.R,s.bk]];
 hbar($('#funnel'),st.map((x,i)=>({l:x[0],v:x[1],t:`${fmt(x[1])}  (${pct(x[1],s.n)} of scheduled${x[2]!=null?', '+pct(x[1],x[2])+' of '+['','scheduled','done','done','offers','booked'][i]:''})`,tip:`${x[0]}: ${fmt(x[1])}`,c:i===5?'#1b64be':'var(--s1)'})).concat([{l:'Forfeited',v:s.Fo,t:`${s.Fo} (${pct(s.Fo,s.res)} of resolved bookings)`,c:'var(--s2)',tip:'Post-booking loss'}]),{lw:90,rp:300});
 const gm=group(rows,r=>r[F.d].slice(0,7)),ms=[...gm.keys()].sort();
 vbar($('#mVol'),ms.map(m=>{const x=S(gm.get(m));return{l:mName(m),v:x.n,t:fmt(x.n),tip:`${mName(m)}: ${x.n} scheduled, ${x.done} done, ${x.bk} booked`}}));
 vbar($('#mRate'),ms.map(m=>{const x=S(gm.get(m));return{l:mName(m),v:x.n?x.bk/x.n:0,t:pct(x.bk,x.n),tip:`${mName(m)}: ${x.bk} bookings / ${x.n} visits`,c:m>='2026-10'?'#84b9f3':'var(--s1)'}}));
 // ---- CP page
 const gc=group(rows,F.cp),cpRows=[...gc.entries()].map(([cp,rs])=>{const x=S(rs),m=D.cps[cp];return{cp,m,x,rate:x.bk/x.n,adj:(x.bk+D.meta.k*NETB)/(x.n+D.meta.k)}});
 const segOrder=['E. Consistent high performer','C. Hidden high potential','B. Fast closer','F. Converts but forfeits','A. High volume, low conversion','D. Dormant - lapsed','D. Dormant - never activated'];
 const segDesc={'E':'25+ visits, booking rate ≥1.5× network (7.4%), forfeiture ≤ network, active','C':'<25 visits, ≥2 bookings, adjusted booking rate ≥1.25× network, forfeits < half of bookings','B':'≥2 bookings, median ≤5 days from visit to booking','F':'≥3 bookings and ≥50% of resolved bookings forfeited','A':'25+ visits and booking rate below the 4.9% network average','Dl':'Had visits, but none in the last 45 days of data (since 9 Oct 2026)','Dn':'Onboarded, but no visits at all from Jun to Nov 2026'};
 const segAct={'E':'More inventory exposure, priority lead allocation','C':'Give more qualified leads; review after 60 days','B':'Relationship management; share new listings first; check token and loan status on fast deals','F':'Loan pre-check and minimum token before booking','A':'Sales training, buyer pre-qualification, no-show control; lower lead priority for CPs with zero bookings','Dl':'Reactivation: RM call, targeted inventory in home locality, 30-day visit incentive','Dn':'Activation campaign: onboarding refresh, app training; review after 90 days inactive'};
 $('#segs').innerHTML=segOrder.map(sg=>{const ids=Object.entries(D.cps).filter(([c,m])=>m.segs.includes(sg)).map(([c])=>c);const L=sg[0],dk=sg.includes('never')?'Dn':sg.includes('lapsed')?'Dl':L;
  return `<div class="segbox" style="border-color:${{E:'#257de0',C:'#00b894',B:'#6a4ce2',F:'#dc3c3d',A:'#f47230',D:'#8a8f98'}[L]}"><b>${sg}</b> <span class="tag ${L}">${ids.length} CPs</span><div class="note" style="margin:2px 0">${segDesc[dk]}<br><i>Action:</i> ${segAct[dk]}</div><div class="ids">${ids.length>40?ids.slice(0,40).join(', ')+' … (+'+(ids.length-40)+' more, see workbook)':ids.join(', ')}</div></div>`}).join('');
 // scatter
 const el=$('#scatter'),W=el.clientWidth||700,H=330,pl=48,pb=34,maxX=Math.max(...cpRows.map(c=>c.x.n),10)*1.05,maxY=Math.max(.5,...cpRows.map(c=>c.rate))*1.05;
 const X=v=>pl+(W-pl-12)*v/maxX,Y=v=>H-pb-(H-pb-10)*v/maxY,col=c=>{const p=c.m.seg.slice(0,2);return p==='E.'||p==='C.'?'#257de0':p==='A.'?'#f47230':'#b8bec7'};
 $('#scLeg').innerHTML='<span><i style="background:#257de0"></i>High performer / hidden potential</span><span><i style="background:#f47230"></i>High volume, low conversion</span><span><i style="background:#b8bec7"></i>Other</span>';
 let sv=`<svg width="${W}" height="${H}">`;[0,.1,.2,.3,.4,.5].filter(t=>t<=maxY).forEach(t=>sv+=`<line x1="${pl}" x2="${W-10}" y1="${Y(t)}" y2="${Y(t)}" stroke="#eef0f3"/><text class="axis" x="${pl-6}" y="${Y(t)+4}" text-anchor="end">${t*100}%</text>`);
 [0,20,40,60,80].filter(t=>t<=maxX).forEach(t=>sv+=`<text class="axis" x="${X(t)}" y="${H-pb+16}" text-anchor="middle">${t}</text>`);
 sv+=`<text class="axis" x="${(W+pl)/2}" y="${H-4}" text-anchor="middle">Scheduled visits</text><line x1="${pl}" x2="${W-10}" y1="${Y(NETB)}" y2="${Y(NETB)}" stroke="#8a8f98" stroke-dasharray="4 3"/><text class="axis" x="${W-12}" y="${Y(NETB)-4}" text-anchor="end">network ${pct(NET.bk,NET.n)}</text>`;
 [...cpRows].sort((a,b)=>col(a)==='#b8bec7'?-1:1).forEach(c=>sv+=`<circle data-tip="<b>${c.cp}</b> · ${c.m.type}<br>${c.x.n} visits, ${c.x.bk} bookings (${pct(c.x.bk,c.x.n)})<br>Reg ${c.x.R} · Forf ${c.x.Fo} · Pend ${c.x.P}<br>${c.m.seg}" cx="${X(c.x.n)}" cy="${Y(c.rate)}" r="${5}" fill="${col(c)}" stroke="#fff" stroke-width="1.5" opacity=".9"/>`);
 el.innerHTML=sv+'</svg>';
 // leaderboard
 window._lb=cpRows;drawLB();
 const ff=cpRows.filter(c=>c.x.Fo>0).sort((a,b)=>b.x.Fo-a.x.Fo||b.x.n-a.x.n).slice(0,15);
 hbar($('#cpForf'),ff.map(c=>({l:c.cp,v:c.x.Fo,t:`${c.x.Fo} of ${c.x.bk} bookings (reg ${c.x.R})`,c:'var(--s2)',tip:`${c.cp}: ${c.x.Fo} forfeited, ${c.x.R} registered, ${c.x.P} pending`})),{lw:60,rh:20});
 const dm=Object.entries(D.cps).filter(([c,m])=>m.seg.startsWith('D.')).sort((a,b)=>(b[1].dsl??999)-(a[1].dsl??999));
 $('#dorm').innerHTML='<tr><th>CP</th><th>Type</th><th>Home locality</th><th>Onboarded</th><th>Last visit</th><th class="n">Days since</th><th>Status</th></tr>'+dm.map(([c,m])=>`<tr><td>${c}</td><td>${m.type}</td><td>${m.home}</td><td>${m.onb}</td><td>${m.last||'–'}</td><td class="n">${m.dsl??'–'}</td><td>${m.seg.includes('never')?'Never activated':'Lapsed'}</td></tr>`).join('');
 // ---- locality & RM
 const gl=[...group(rows,F.loc).entries()].map(([k,rs])=>({k,x:S(rs)})).sort((a,b)=>b.x.bk/b.x.n-a.x.bk/a.x.n);
 hbar($('#locRate'),gl.map(o=>({l:o.k,v:o.x.bk/o.x.n,t:`${pct(o.x.bk,o.x.n)}  (${o.x.bk}/${o.x.n})`,tip:`${o.k}: ${o.x.n} visits, no-show ${pct(o.x.ns,o.x.n)}, ${o.x.bk} bookings, ${o.x.R} registered, ${o.x.Fo} forfeited`})),{ref:NETB,refl:'network'});
 stack($('#locOut'),gl.slice().sort((a,b)=>b.x.bk-a.x.bk).map(o=>({l:o.k,parts:[{n:'registered',v:o.x.R,c:'#257de0'},{n:'forfeited',v:o.x.Fo,c:'#f47230'},{n:'pending',v:o.x.P,c:'#00b894'}]})));
 const gr=[...group(rows,F.rm).entries()].map(([k,rs])=>({k,x:S(rs)})).sort((a,b)=>b.x.bk/b.x.n-a.x.bk/a.x.n);
 hbar($('#rmRate'),gr.map(o=>({l:o.k,v:o.x.bk/o.x.n,t:`${pct(o.x.bk,o.x.n)}  (${o.x.bk}/${o.x.n})`,c:o.k==='Unassigned'?'#b8bec7':'var(--s1)',tip:`${o.k}: ${o.x.n} visits, ${o.x.done} done, ${o.x.bk} bookings`})),{ref:NETB,refl:'network',lw:90});
 stack($('#rmOut'),gr.slice().sort((a,b)=>b.x.bk-a.x.bk).map(o=>({l:o.k,parts:[{n:'registered',v:o.x.R,c:'#257de0'},{n:'forfeited',v:o.x.Fo,c:'#f47230'},{n:'pending',v:o.x.P,c:'#00b894'}]})),{lw:90});
 const tbl=(arr,lab)=>`<tr><th>${lab}</th><th class="n">Sched.</th><th class="n">Done</th><th class="n">No-show</th><th class="n">Bookings</th><th class="n">Visit→book</th><th class="n">Reg.</th><th class="n">Forf.</th><th class="n">Pend.</th><th class="n">Forf. % resolved</th><th class="n">Avg token ₹</th><th class="n">Avg days to book</th></tr>`+
  arr.map(o=>`<tr><td>${o.k}</td><td class="n">${o.x.n}</td><td class="n">${o.x.done}</td><td class="n">${pct(o.x.ns,o.x.n)}</td><td class="n">${o.x.bk}</td><td class="n">${pct(o.x.bk,o.x.n)}</td><td class="n">${o.x.R}</td><td class="n">${o.x.Fo}</td><td class="n">${o.x.P}</td><td class="n">${pct(o.x.Fo,o.x.res,0)}</td><td class="n">${o.x.tok.length?fmt(Math.round(mean(o.x.tok))):'–'}</td><td class="n">${o.x.dtb.length?mean(o.x.dtb).toFixed(1):'–'}</td></tr>`).join('');
 $('#locT').innerHTML=tbl(gl.slice().sort((a,b)=>b.x.n-a.x.n),'Locality');$('#rmT').innerHTML=tbl(gr.slice().sort((a,b)=>a.k<b.k?-1:1),'RM');
 // ---- funnel & DQ
 $('#stageT').innerHTML='<tr><th>Stage</th><th class="n">Count</th><th class="n">% of scheduled</th><th>Base</th><th class="n">Stage conversion</th><th class="n">Lost at stage</th></tr>'+
  [['Scheduled',s.n,null,''],['Done',s.done,s.n,'Scheduled'],['Revisit',s.rv,s.done,'Done'],['Offer',s.off,s.done,'Done'],['Booked',s.bk,s.off,'Offer'],['Registered',s.R,s.res,'Resolved bookings'],['Forfeited',s.Fo,s.res,'Resolved bookings']]
  .map(x=>`<tr><td>${x[0]}</td><td class="n">${fmt(x[1])}</td><td class="n">${pct(x[1],s.n)}</td><td>${x[3]}</td><td class="n">${x[2]!=null?pct(x[1],x[2]):'–'}</td><td class="n">${x[2]!=null&&x[0]!=='Forfeited'&&x[0]!=='Registered'?fmt(x[2]-x[1]):(x[0]==='Forfeited'?fmt(x[1]):'–')}</td></tr>`).join('')+
  `<tr><td colspan="6" class="note" style="white-space:normal">Non-completed visits: ${s.ns} no-shows, ${s.gr} gate rejected, ${s.cn} cancelled. Revisit and Offer both use completed visits as their base, because offers can happen without a revisit. ${s.off-s.bk} offers did not convert to a booking.</td></tr>`;
 const ltb=[['Same day',r=>r[F.lt]===0],['1–2 days',r=>r[F.lt]>=1&&r[F.lt]<=2],['3–5 days',r=>r[F.lt]>=3&&r[F.lt]<=5],['6–7 days',r=>r[F.lt]>=6]];
 vbar($('#ltNs'),ltb.map(([l,f])=>{const x=S(rows.filter(f));return{l,v:x.n?x.ns/x.n:0,t:pct(x.ns,x.n),tip:`${l}: ${x.ns} no-shows of ${x.n}`,c:'var(--s2)'}}),{h:210});
 const dn=rows.filter(r=>r[F.st]==='D');
 vbar($('#revB'),[0,1,2,3].map(v=>{const x=S(dn.filter(r=>Math.min(r[F.rv],3)===v));return{l:v===0?'None':v===3?'3+':String(v),v:x.n?x.bk/x.n:0,t:pct(x.bk,x.n),tip:`${v} revisits: ${x.bk}/${x.n} booked`}}),{h:190});
 const fbs=['Liked','Layout issue','Loan issue','Location issue','Price high','Thinking',''];
 hbar($('#fbB'),fbs.map(f=>{const x=S(dn.filter(r=>r[F.fb]===f));return{l:f||'Not captured',v:x.n?x.bk/x.n:0,t:`${pct(x.bk,x.n)} (${x.bk}/${x.n})`,c:f?'var(--s1)':'var(--s2)',tip:`${f||'Not captured'}: ${x.n} done visits`}}).sort((a,b)=>b.v-a.v),{lw:95,rh:22});
 const res=rows.filter(r=>r[F.bs]==='R'||r[F.bs]==='F');
 vbar($('#tokF'),[25000,50000,100000,200000].map(t=>{const g=res.filter(r=>r[F.tok]===t),f=g.filter(r=>r[F.bs]==='F').length;return{l:'₹'+(t>=100000?t/100000+'L':t/1000+'k'),v:g.length?f/g.length:0,t:g.length?pct(f,g.length,0):'–',tip:`₹${fmt(t)}: ${f} forfeited of ${g.length} resolved`,c:t<100000?'var(--s2)':'var(--s1)'}}),{h:190});
 vbar($('#dtbF'),[['1–3',1,3],['4–10',4,10],['11–30',11,30],['31+',31,999]].map(([l,a,b])=>{const g=res.filter(r=>r[F.dtb]>=a&&r[F.dtb]<=b),f=g.filter(r=>r[F.bs]==='F').length;return{l:l+' d',v:g.length?f/g.length:0,t:g.length?pct(f,g.length,0):'–',tip:`${l} days: ${f}/${g.length} forfeited`,c:l==='11–30'?'var(--s2)':'var(--s1)'}}),{h:190});
 vbar($('#bfB'),[['<0.90',0,.9],['0.90–0.99',.9,1],['≥1.00',1,9]].map(([l,a,b])=>{const x=S(rows.filter(r=>r[F.bf]>=a&&r[F.bf]<b));return{l,v:x.n?x.bk/x.n:0,t:pct(x.bk,x.n),tip:`Budget fit ${l}: ${x.bk}/${x.n} booked`}}),{h:190});
 const un=rows.filter(r=>r[F.rm]==='Unassigned').length,nd=s.n-s.done;
 const di=[['Done visits without feedback',s.fbm,s.done],['Visits with no RM assigned',un,s.n],['Non-completed visits with no reason field',nd,s.n],['Offers with no outcome or lost reason',s.off-s.bk,s.off],['Forfeitures with no reason captured',s.Fo,s.Fo],['Agreement pending (unresolved)',s.P,s.bk]];
 $('#dqI').innerHTML='<table><tr><th>Indicator</th><th class="n">Records</th><th class="n">Share</th></tr>'+di.map(d=>`<tr><td style="white-space:normal">${d[0]}</td><td class="n">${fmt(d[1])} / ${fmt(d[2])}</td><td class="n"><b class="warn">${pct(d[1],d[2],0)}</b></td></tr>`).join('')+`<tr><td style="white-space:normal">Exact duplicate rows removed (full data)</td><td class="n">${D.meta.dup_removed} / ${fmt(D.meta.raw)}</td><td class="n">${pct(D.meta.dup_removed,D.meta.raw,1)}</td></tr></table>`;
 $('#dqT').innerHTML='<tr><th>#</th><th>Issue</th><th>Column</th><th class="n">Records</th><th>Business impact</th><th>Treatment in this analysis</th><th>Recommended fix</th></tr>'+D.meta.dq.map((d,i)=>`<tr><td>${i+1}</td><td style="white-space:normal">${d.issue}</td><td>${d.column}</td><td class="n">${fmt(d.records)}</td><td style="white-space:normal">${d.impact}</td><td style="white-space:normal">${d.treatment}</td><td style="white-space:normal">${d.recommendation}</td></tr>`).join('');
}
let sortK='rank',sortD=1;
function drawLB(){const cols=[['rank','Rank',c=>c.m.rank],['cp','CP',c=>c.cp],['type','Type',c=>c.m.type],['seg','Segment',c=>c.m.seg],['n','Sched.',c=>c.x.n],['done','Done',c=>c.x.done],['ns','No-show %',c=>c.x.ns/c.x.n],['rv','Revisit %',c=>c.x.done?c.x.rv/c.x.done:0],['bk','Book.',c=>c.x.bk],['rate','Visit→book',c=>c.rate],['adj','Adj. rate',c=>c.adj],['R','Reg.',c=>c.x.R],['F','Forf.',c=>c.x.Fo],['P','Pend.',c=>c.x.P],['tok','Med. token',c=>median(c.x.tok)||0],['dtb','Med. days to book',c=>median(c.x.dtb)??999],['score','Score',c=>c.m.score],['act','Recommended action',c=>c.m.act]];
 const fmtc={ns:v=>pct(v,1),rv:v=>pct(v,1),rate:v=>pct(v,1),adj:v=>pct(v,1),tok:v=>v?'₹'+fmt(v):'–',dtb:v=>v===999?'–':v};
 const g=cols.find(c=>c[0]===sortK)[2],arr=[..._lb].sort((a,b)=>{const x=g(a),y=g(b);return (x>y?1:x<y?-1:0)*sortD});
 $('#lb').innerHTML='<tr>'+cols.map(c=>`<th data-k="${c[0]}" class="${['cp','type','seg','act'].includes(c[0])?'':'n'}">${c[1]}${sortK===c[0]?(sortD>0?' ▲':' ▼'):''}</th>`).join('')+'</tr>'+
 arr.map(c=>'<tr>'+cols.map(k=>{const v=k[2](c);return k[0]==='seg'?`<td><span class="tag ${v.startsWith('Core')?'X':v[0]}">${v}</span></td>`:`<td class="${['cp','type','act'].includes(k[0])?'':'n'}">${fmtc[k[0]]?fmtc[k[0]](v):v??'–'}</td>`}).join('')+'</tr>').join('');
 $('#lb').querySelectorAll('th').forEach(th=>th.onclick=()=>{const k=th.dataset.k;if(sortK===k)sortD=-sortD;else{sortK=k;sortD=['rank','cp','type','seg','act','dtb'].includes(k)?1:-1}drawLB()})}
document.querySelectorAll('.filters select,.filters input').forEach(e=>e.addEventListener('change',render));$('#fCp').addEventListener('input',()=>{const v=$('#fCp').value.trim().toUpperCase();if(!v||D.cps[v])render()});
$('#reset').onclick=()=>{$('#fFrom').value=months[0];$('#fTo').value=months[months.length-1];['#fLoc','#fRm','#fType','#fBs','#fCp'].forEach(s=>$(s).value='');render()};
$('#nav').onclick=e=>{const b=e.target.closest('button');if(!b)return;document.querySelectorAll('nav button').forEach(x=>x.classList.toggle('on',x===b));document.querySelectorAll('.page').forEach(p=>p.classList.toggle('on',p.id===b.dataset.p));render()};
addEventListener('resize',()=>{clearTimeout(window._r);window._r=setTimeout(render,150)});
const h=new URLSearchParams(location.search).get('page')||location.hash.slice(1);if(['p1','p2','p3','p4'].includes(h)){document.querySelector(`[data-p=${h}]`).click();setTimeout(()=>scrollTo(0,0),0)}else render();
</script></body></html>"""
open(OUT, "w", encoding="utf-8").write(HTML.replace("__DATA__", DATA))
print("wrote", OUT, os.path.getsize(OUT) // 1024, "KB")

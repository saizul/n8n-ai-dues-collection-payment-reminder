"""Custom web UIs for the fork-E projects (served by the n8n workflow itself through Respond to Webhook).
Apple-like light glass, responsive, no emoji/icons on buttons. Plain JS + inline SVG charts.
Shares the base theme with ui_b.py / ui_c.py. All sample data is fictional (people, companies, numbers)."""
import json as _json
from ui_c import page as _page


def page(title, desc, extra_css, body_html, js, repo):
    return _page(title, desc, extra_css, body_html, js, repo).replace("Running 4 connected workflows", "Running 5 connected workflows")


# ------------------------------------------------------------------------------------------------
# Sample data (fictional)
# ------------------------------------------------------------------------------------------------
SAMPLE_CONTRACT = """SERVICE AGREEMENT

This Service Agreement ("Agreement") is made on 1 December 2026 between Meghna Fresh Foods Ltd., House 12, Road 7, Dhanmondi, Dhaka (the "Client"), and Nilkhet Digital Solutions Ltd., Level 4, 22 Kazi Nazrul Islam Avenue, Dhaka (the "Service Provider").

1. Services. The Service Provider shall design, build and maintain an online ordering website and mobile app for the Client, as described in Schedule A.

2. Term. This Agreement starts on 1 January 2027 and continues for twelve (12) months. It shall automatically renew for successive periods of twelve (12) months unless the Service Provider gives written notice of non-renewal at least ninety (90) days before the end of the current term.

3. Fees and Payment. The Client shall pay a monthly fee of BDT 1,50,000. The Service Provider shall invoice at the end of each month and the Client shall pay within ninety (90) days of receiving the invoice.

4. Delays. If any milestone in Schedule A is delayed, the Service Provider shall pay a penalty of 2% of the monthly fee per day of delay, deducted from the next invoice.

5. Termination. The Client may terminate this Agreement at any time, for any reason or no reason, without prior notice to the Service Provider. The Service Provider may terminate this Agreement only by giving one hundred and eighty (180) days written notice to the Client.

6. Liability. The Service Provider shall be liable for any and all losses, damages, claims and costs suffered by the Client arising from the services, including indirect and consequential losses and loss of profit.

7. Intellectual Property. All intellectual property rights in the website, the app and all related materials, including any pre-existing tools, templates, source code and know-how of the Service Provider, shall vest in and belong exclusively to the Client from the date of creation.

8. Non-compete. During this Agreement and for a period of twenty-four (24) months after it ends, the Service Provider shall not provide similar services to any competitor of the Client in Bangladesh.

9. Governing Law and Disputes. This Agreement is governed by the laws of Singapore and any dispute shall be resolved exclusively by the courts of Singapore.

10. Entire Agreement. This Agreement is the entire agreement between the parties and replaces all earlier discussions.

Signed for the Client: Arif Hossain, Director, NID 1990123456, arif@meghnafresh.example
Signed for the Service Provider: Farzana Akter, Managing Director, mobile 01711-000000"""

SAMPLE_RENTAL_BN = """বাড়ি ভাড়ার চুক্তিপত্র

এই চুক্তিপত্র ১ জানুয়ারি ২০২৭ তারিখে বাড়িওয়ালা জনাব মোঃ করিম উদ্দিন, বাড়ি নং ১৮, রোড ৩, সেকশন ১০, মিরপুর, ঢাকা (প্রথম পক্ষ) এবং ভাড়াটিয়া জনাব রাশেদ হাসান, মোবাইল ০১৭১১-০০০০০০ (দ্বিতীয় পক্ষ)-এর মধ্যে সম্পাদিত হলো।

১. মেয়াদ: এই চুক্তির মেয়াদ ১ জানুয়ারি ২০২৭ থেকে ১১ (এগারো) মাস।

২. ভাড়া: মাসিক ভাড়া ২৫,০০০ (পঁচিশ হাজার) টাকা, যা প্রতি মাসের ৫ তারিখের মধ্যে পরিশোধ করতে হবে। গ্যাস, পানি ও বিদ্যুৎ বিল ভাড়াটিয়া আলাদাভাবে পরিশোধ করবেন।

৩. বিলম্ব জরিমানা: নির্ধারিত তারিখের পর ভাড়া পরিশোধ করলে ভাড়াটিয়াকে প্রতিদিন ৫০০ টাকা জরিমানা দিতে হবে।

৪. অগ্রিম: ভাড়াটিয়া চুক্তির শুরুতে ৬ (ছয়) মাসের ভাড়া অগ্রিম হিসেবে প্রদান করবেন। বাসা ছাড়ার সময় অগ্রিমের মধ্যে ২ (দুই) মাসের ভাড়া ফেরতযোগ্য নয়।

৫. ভাড়া বৃদ্ধি: বাড়িওয়ালা প্রয়োজনে যেকোনো সময় ভাড়া বৃদ্ধি করতে পারবেন।

৬. চুক্তি বাতিল: বাড়িওয়ালা যেকোনো সময় কোনো কারণ দর্শানো ছাড়াই ৭ (সাত) দিনের নোটিশে চুক্তি বাতিল করতে পারবেন। ভাড়াটিয়া বাসা ছাড়তে চাইলে কমপক্ষে ৩ (তিন) মাস আগে লিখিত নোটিশ দিতে হবে।

৭. ব্যবহার: ভাড়াটিয়া বাড়িওয়ালার লিখিত অনুমতি ছাড়া বাসার কাঠামোগত কোনো পরিবর্তন বা সাবলেট করতে পারবেন না।

৮. বিরোধ নিষ্পত্তি: এই চুক্তি নিয়ে কোনো মতবিরোধ হলে বাড়িওয়ালার সিদ্ধান্তই চূড়ান্ত বলে গণ্য হবে।

প্রথম পক্ষ: মোঃ করিম উদ্দিন, জাতীয় পরিচয়পত্র নং ১৯৮৫১২৩৪৫৬৭৮৯
দ্বিতীয় পক্ষ: রাশেদ হাসান"""

SAMPLE_REF = "2026-12-20"   # the sample ledger's "today"; the server and the UI move every date so the sample always looks current
_LEDGER = [
    # customer_id, customer, area, phone, invoice_no, invoice_date, due_date, amount, paid, last_payment_date, promised_date, promised_amount, channel
    ("SMP-01", "Rahim General Store", "Mirpur 10", "01000-000011", "INV-2410", "2026-08-10", "2026-09-09", 84500, 20000, "2026-09-20", "", "", "bKash"),
    ("SMP-01", "Rahim General Store", "Mirpur 10", "01000-000011", "INV-2466", "2026-09-02", "2026-10-02", 46200, 0, "", "", "", "bKash"),
    ("SMP-02", "Shapla Super Shop", "Dhanmondi", "01000-000012", "INV-2501", "2026-10-15", "2026-11-14", 62000, 0, "2026-10-05", "2026-12-10", 30000, "Bank"),
    ("SMP-03", "Nur Pharmacy", "Mohammadpur", "01000-000013", "INV-2533", "2026-11-01", "2026-12-01", 18750, 0, "", "", "", "Nagad"),
    ("SMP-04", "Al-Madina Traders", "Old Dhaka", "01000-000014", "INV-2380", "2026-07-20", "2026-08-19", 125000, 50000, "2026-09-01", "", "", "Bank"),
    ("SMP-04", "Al-Madina Traders", "Old Dhaka", "01000-000014", "INV-2455", "2026-08-28", "2026-09-27", 38400, 0, "", "", "", "Bank"),
    ("SMP-05", "Bismillah Rice Agency", "Mirpur 1", "01000-000015", "INV-2520", "2026-10-28", "2026-11-27", 72300, 0, "2026-10-20", "2026-12-23", 72300, "bKash"),
    ("SMP-06", "Green Leaf Mart", "Uttara", "01000-000016", "INV-2547", "2026-11-12", "2026-12-12", 24900, 0, "2026-11-30", "", "", "Nagad"),
    ("SMP-06", "Green Leaf Mart", "Uttara", "01000-000016", "INV-2580", "2026-12-05", "2027-01-04", 31000, 0, "", "", "", "Nagad"),
    ("SMP-07", "Sonali Fashion House", "Mirpur 10", "01000-000017", "INV-2476", "2026-09-10", "2026-10-10", 58000, 10000, "2026-10-25", "", "", "bKash"),
    ("SMP-08", "Ma Telecom & Variety", "Mohammadpur", "01000-000018", "INV-2489", "2026-09-25", "2026-10-25", 21600, 0, "", "", "", "Cash"),
    ("SMP-09", "City Bakery", "Dhanmondi", "01000-000019", "INV-2560", "2026-11-20", "2026-12-22", 15400, 0, "2026-11-18", "", "", "bKash"),
    ("SMP-10", "Khan Hardware", "Old Dhaka", "01000-000020", "INV-2420", "2026-08-25", "2026-09-24", 67800, 0, "", "", "", "Bank"),
    ("SMP-11", "Rupali Cosmetics", "Uttara", "01000-000021", "INV-2512", "2026-10-20", "2026-11-19", 33250, 15000, "2026-12-01", "", "", "Nagad"),
    ("SMP-12", "Hasan Electronics", "Mirpur 1", "01000-000022", "INV-2398", "2026-08-01", "2026-08-31", 96000, 0, "2026-07-15", "2026-11-30", 50000, "Bank"),
    ("SMP-13", "Fresh Fruits Corner", "Uttara", "01000-000023", "INV-2575", "2026-12-01", "2026-12-31", 12600, 0, "", "", "", "bKash"),
    ("SMP-14", "Tasnim Stationery", "Mohammadpur", "01000-000024", "INV-2441", "2026-09-01", "2026-10-01", 9800, 9800, "2026-10-02", "", "", "Cash"),
    ("SMP-14", "Tasnim Stationery", "Mohammadpur", "01000-000024", "INV-2552", "2026-11-15", "2026-12-15", 14200, 0, "", "", "", "Cash"),
]
_HEAD = "customer_id,customer,area,phone,invoice_no,invoice_date,due_date,amount,paid,last_payment_date,promised_date,promised_amount,channel"
SAMPLE_LEDGER = _HEAD + "\n" + "\n".join(",".join('"%s"' % v if isinstance(v, str) and ("," in v or "&" in v) else str(v) for v in r) for r in _LEDGER)

# ------------------------------------------------------------------------------------------------
# E1 · AI Contract Review & Risk Flagger
# ------------------------------------------------------------------------------------------------
CONTRACT_CSS = r"""
.grid{grid-template-columns:420px 1fr}
.grid>*{min-width:0}
@media(max-width:980px){.grid{grid-template-columns:1fr}}
textarea#ct{min-height:360px;font-size:13px}
.btns button{white-space:nowrap}
.legal{margin-top:12px;padding:10px 12px;border-radius:12px;background:#f5f7fb;border:1px solid var(--line);font-size:12.5px;line-height:1.5;color:var(--mute)}
.hero{display:grid;grid-template-columns:230px minmax(0,1fr);gap:18px;align-items:center}
.hero>*,.kpis>*{min-width:0}
.hk{margin:14px 0 0}.hk .kpi{padding:12px 14px}.hk .kpi .v{font-size:24px}
@media(max-width:720px){.hk{grid-template-columns:repeat(2,1fr)}}
@media(max-width:720px){.hero{grid-template-columns:1fr}}
.sev{display:inline-block;padding:3px 10px;border-radius:999px;font-size:11.5px;font-weight:700;white-space:nowrap}
.sev-High{background:#fde8e9;color:#a8262b}.sev-Medium{background:#fff3dc;color:#8a5a00}.sev-Low{background:#eef1f6;color:#4d5b70}.sev-fav{background:#e6f6ec;color:#17733f}
.risk{border:1px solid var(--line);border-left:5px solid var(--c);border-radius:16px;padding:14px 16px;margin:10px 0;background:#fff}
.risk h4{margin:0 0 4px;font-size:15px;color:var(--ink);display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.risk p{margin:6px 0;line-height:1.55;font-size:14px}
.risk .ask{color:#1d4fb8}
details{margin-top:6px}summary{cursor:pointer;font-size:12.5px;color:var(--mute)}
.quote{margin:6px 0 0;padding:9px 12px;border-radius:10px;background:#f7f8fb;border:1px solid #eef1f6;font-size:13px;line-height:1.55;color:var(--ink2);font-style:italic}
.rl{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:8px}
@media(max-width:820px){.rl{grid-template-columns:1fr}}
.rl .old,.rl .new{border-radius:12px;padding:10px 12px;font-size:13.5px;line-height:1.55;white-space:pre-wrap}
.rl .old{background:#fff5f5;border:1px solid #f5c2c4;color:#7a1d22;text-decoration:line-through;text-decoration-color:rgba(168,38,43,.35)}
.rl .new{background:#f1fbf4;border:1px solid #bfe6cc;color:#14532d}
.rl b{display:block;font-size:11px;letter-spacing:.06em;text-transform:uppercase;margin-bottom:4px;text-decoration:none}
.vf{font-size:11px;font-weight:650;padding:2px 8px;border-radius:999px}.vf.y{background:#e6f6ec;color:#17733f}.vf.n{background:#fff3dc;color:#8a5a00}
.msg{white-space:pre-wrap;background:#fff;border:1px solid #dfe8fb;border-radius:12px;padding:12px 14px;font-size:13.5px;line-height:1.6;margin-top:8px;color:var(--ink2)}
"""

CONTRACT_BODY = r"""<div class="wrap">
<div class="top"><span class="kick">LIVE n8n DEMO · 5 CONNECTED WORKFLOWS</span><span class="brand">by <a href="https://saizul.com/" target="_blank" rel="noopener">Saizul Amin</a></span></div>
<h1>AI Contract Review &amp; Risk Flagger</h1>
<p class="lead">Paste a contract in English or Bangla. n8n splits it into clauses and checks every quote against your text, a rules engine in code scores the risks (one-sided termination, unlimited liability, late fees, auto-renewal, foreign courts, missing clauses and more), and free AI explains each risk in plain words, drafts safer wording and writes the negotiation email.</p>
<p class="bn">চুক্তির লেখা দিন: কোন ধারা ঝুঁকিপূর্ণ, কোন ধারা নেই, কী বদলাতে বলবেন আর অন্য পক্ষকে কী লিখবেন, সব এক জায়গায়। ঝুঁকির স্কোর কোডে হয়; AI শুধু সহজ ভাষায় ব্যাখ্যা আর নতুন লেখা দেয়। এটি আইনি পরামর্শ নয়।</p>
<div class="flow"><span>Contract in (phone, email, NID masked)</span><i>→</i><span class="ai">SW1 · Clause extraction + quote check</span><i>→</i><span>SW2 · Risk rules engine (code) + plain explanations</span><i>→</i><span class="ai">SW3 · Redlines, email, summary</span><i>→</i><span>Report</span></div>
<div class="grid">
<div class="glass panel">
<div class="row2"><div><label for="role">Your side</label><select id="role"><option>Service provider / vendor</option><option>Client / buyer</option><option>Tenant</option><option>Landlord</option><option>Not sure</option></select></div>
<div><label for="ctype">Contract type</label><select id="ctype"><option>Detect automatically</option><option>Service agreement</option><option>Rental / lease deed</option><option>NDA</option><option>Supply / sales agreement</option><option>Employment / consultancy</option><option>Other</option></select></div></div>
<div class="row2"><div><label for="lang">Explain in</label><select id="lang"><option>English</option><option>Bangla</option></select></div>
<div><label for="co">Your name or company</label><input id="co" maxlength="80" placeholder="for the email sign-off"></div></div>
<label for="ct">Contract text</label><textarea id="ct" placeholder="Paste the contract here (fictional parties only)..."></textarea>
<div class="hint">Up to about 30,000 characters. Phone numbers, email addresses, NID and bank account numbers are masked before any AI call.</div>
<div class="btns"><button id="go" class="primary">Review contract</button><button id="s1">Service agreement sample</button><button id="s2">Bangla rental sample</button><button id="clear">Clear</button></div>
<div class="legal"><b>Not legal advice.</b> This demo flags common risks with fixed rules and a free AI model. It can miss things and it is not a lawyer. Ask a qualified lawyer before you sign anything important.</div>
</div>
<div id="out"><div class="glass empty"><b>Your contract review appears here</b>Load a sample (an unfair English service agreement, or a Bangla house rental deed) or paste your own contract, then press Review contract.</div></div>
</div>
<div id="out2" style="margin-top:6px"></div>
__FOOT__
</div>"""

CONTRACT_JS = r"""
const API = '__API__';
const S1 = __S1__, S2 = __S2__;
const NAMES = { parties: 'Parties', term: 'Contract period', payment: 'Payment', late_fee: 'Late fee', termination: 'Termination', notice: 'Notice', liability: 'Liability', indemnity: 'Indemnity', ip: 'Ownership / IP',
  confidentiality: 'Confidentiality', non_compete: 'Non-compete', governing_law: 'Governing law', dispute_resolution: 'Disputes', auto_renewal: 'Auto-renewal', deposit: 'Advance / deposit', force_majeure: 'Force majeure', other: 'Other' };
const COL = { High: '#e0484e', Medium: '#e6a019', Low: '#9aa6b8' };
$('#s1').onclick = () => { $('#ct').value = S1; $('#role').value = 'Service provider / vendor'; $('#ctype').value = 'Service agreement'; $('#lang').value = 'English'; $('#co').value = 'Nilkhet Digital Solutions Ltd.'; };
$('#s2').onclick = () => { $('#ct').value = S2; $('#role').value = 'Tenant'; $('#ctype').value = 'Rental / lease deed'; $('#lang').value = 'Bangla'; $('#co').value = 'রাশেদ হাসান'; };
$('#clear').onclick = () => { $('#ct').value = ''; };
let R = null;
$('#go').onclick = async () => {
  const btn = $('#go'); btn.disabled = true; btn.textContent = 'Reviewing…'; $('#out2').innerHTML = '';
  const timer = runSteps(['Masking phone, email, NID and bank numbers', 'SW1 · AI splits the contract into clauses', 'SW1 · Code checks every quote against your text', 'SW2 · Rules engine scores the risks', 'SW2 · AI explains each risk in plain words', 'SW3 · Safer wording, email and summary']);
  try { const j = await callApi(API, { contract: $('#ct').value, role: $('#role').value, ctype: $('#ctype').value, language: $('#lang').value, company: $('#co').value }); clearInterval(timer); R = j.result; render(R); }
  catch (e) { clearInterval(timer); $('#out').innerHTML = '<div class="err">' + esc(e.message) + '</div>'; }
  btn.disabled = false; btn.textContent = 'Review contract';
};
function gauge(v){
  const W = 220, Hh = 130, cx = 110, cy = 115, r = 88, a = Math.PI * (1 - Math.min(100, v) / 100), x = cx + r * Math.cos(a), y = cy - r * Math.sin(a);
  const c = v >= 50 ? '#e0484e' : v >= 25 ? '#e6a019' : '#22a45d';
  return '<svg viewBox="0 0 ' + W + ' ' + Hh + '" width="220" height="130" role="img" aria-label="Risk score ' + v + ' of 100"><path d="M22 115 A88 88 0 0 1 198 115" fill="none" stroke="#eef1f6" stroke-width="18" stroke-linecap="round"/>' +
    (v > 0 ? '<path d="M22 115 A88 88 0 0 1 ' + x.toFixed(1) + ' ' + y.toFixed(1) + '" fill="none" stroke="' + c + '" stroke-width="18" stroke-linecap="round"/>' : '') +
    '<text x="110" y="100" text-anchor="middle" font-size="38" font-weight="800" fill="#0f1b2d">' + v + '</text><text x="110" y="122" text-anchor="middle" font-size="12" fill="#5b6b80">risk score / 100</text></svg>';
}
function report(r){
  const L = ['CONTRACT REVIEW (not legal advice)', 'Risk score: ' + r.score + '/100 (' + r.grade + ')', '', 'VERDICT', r.verdict, '', 'RISKS'];
  r.risks.forEach((x, i) => { L.push((i + 1) + '. [' + (x.favour ? 'In your favour' : x.severity) + '] ' + x.title + (x.ref ? ' (clause ' + x.ref + ')' : ''), '   ' + x.plain, x.ask ? '   Ask for: ' + x.ask : '', x.suggested ? '   Safer wording: ' + x.suggested : '', ''); });
  L.push('SUMMARY', r.summary, '', 'KEY TERMS'); r.key_rows.forEach(k => L.push(k[0] + ': ' + k[1]));
  L.push('', 'NEGOTIATION EMAIL', 'Subject: ' + r.email.subject, '', r.email.body);
  return L.filter(x => x !== null).join('\n');
}
function download(name, text, type){ const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([text], { type: type || 'text/plain;charset=utf-8' })); a.download = name; document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 500); }
function render(r){
  const k = r.counts;
  let h = '<div class="card"><div class="hero"><div style="text-align:center">' + gauge(r.score) + '<div><span class="sev sev-' + (r.score >= 50 ? 'High' : r.score >= 25 ? 'Medium' : 'Low') + '">' + esc(r.grade) + '</span></div></div>' +
    '<div><h3 style="margin:0 0 6px">Verdict <small>' + esc(({ service: 'Service agreement', rental: 'Rental / lease deed', nda: 'NDA', supply: 'Supply / sales', employment: 'Employment / consultancy', other: 'Contract' })[r.ctype] || '') + ' · you are the ' + esc(r.role === 'unsure' ? 'party reviewing' : r.role) + '</small></h3><p style="margin:0 0 10px;line-height:1.6">' + esc(r.verdict) + '</p></div></div>' +
    '<div class="kpis hk"><div class="kpi"><div class="v" style="color:#d93a3f">' + k.High + '</div><div class="l">High</div></div><div class="kpi"><div class="v" style="color:#c27c0e">' + k.Medium + '</div><div class="l">Medium</div></div>' +
    '<div class="kpi"><div class="v" style="color:#5b3cc4">' + k.missing + '</div><div class="l">Missing clauses</div></div><div class="kpi"><div class="v" style="color:#1f9d55">' + k.favour + '</div><div class="l">In your favour</div></div></div></div>';
  h += '<div class="card"><h3>Risks found <small>rules in code, explained by AI · every point traced to the contract wording</small></h3>' + (r.risks.length ? r.risks.map(x => '<div class="risk" style="--c:' + (x.favour ? '#22a45d' : COL[x.severity]) + '"><h4><span class="sev ' + (x.favour ? 'sev-fav">In your favour' : 'sev-' + x.severity + '">' + esc(x.severity)) + '</span>' + esc(x.title) + (x.ref ? ' <span class="muted small">clause ' + esc(x.ref) + '</span>' : '') + (x.points ? ' <span class="muted small">+' + x.points + ' pts</span>' : '') + '</h4>' +
    '<p>' + esc(x.plain) + '</p>' + (x.ask ? '<p class="ask"><b>Ask for:</b> ' + esc(x.ask) + '</p>' : '') + (x.evidence ? '<details><summary>Show the contract wording</summary><div class="quote">' + esc(x.evidence) + '</div></details>' : '') + '</div>').join('') : '<p class="muted">No rule matched. Still read the whole contract carefully.</p>') + '</div>';
  $('#out').innerHTML = h; h = '';
  const red = r.risks.filter(x => !x.favour && x.suggested);
  if (red.length) h += '<div class="card"><h3>Redlines <small>' + red.length + ' clauses · safer wording drafted by AI, checked by code</small></h3>' + red.map((x, i) => '<div style="margin:14px 0 18px"><b style="color:#0f1b2d">' + esc(x.title) + '</b>' + (x.suggest_why ? ' <span class="muted small">' + esc(x.suggest_why) + '</span>' : '') +
    '<div class="rl"><div class="old"><b>' + (x.evidence ? 'Current wording' : 'Currently missing') + '</b>' + esc(x.evidence || 'This contract has no such clause.') + '</div><div class="new"><b>Safer wording</b>' + esc(x.suggested) + '</div></div><button class="sm cp" style="margin-top:8px" data-i="' + i + '">Copy safer wording</button></div>').join('') + '</div>';
  h += '<div class="two"><div class="card"><h3>Negotiation email</h3><div class="msg">' + esc('Subject: ' + r.email.subject + '\n\n' + r.email.body) + '</div><div class="btns" style="margin-top:8px"><button class="sm" id="cpe">Copy email</button><button class="sm" id="dl">Download report (.txt)</button></div></div>' +
    '<div class="card"><h3>One-page summary</h3><p style="line-height:1.65;white-space:pre-wrap;margin:0 0 10px">' + esc(r.summary) + '</p>' + (r.key_rows.length ? '<div class="tbl"><table>' + r.key_rows.map(x => '<tr><td class="muted" style="width:34%">' + esc(x[0]) + '</td><td>' + esc(x[1]) + '</td></tr>').join('') + '</table></div>' : '') + '</div></div>';
  const byType = {}; r.risks.forEach(x => { byType[x.type] = (byType[x.type] || 0) + (x.favour ? 0 : 1); });
  h += '<div class="card"><h3>Clauses <small>' + r.clauses.length + ' found · ' + r.verified_pct + '% of quotes verified against your text · source: ' + esc(r.extract_source) + '</small></h3><div class="tbl"><table><tr><th>Ref</th><th>Type</th><th>What it says</th><th>Check</th><th>Risks</th></tr>' +
    r.clauses.map(c => '<tr><td>' + esc(c.ref || '-') + '</td><td style="white-space:nowrap">' + esc(NAMES[c.type] || c.type) + '</td><td><b>' + esc(c.title) + '</b><div class="small" style="margin-top:3px">' + esc(c.summary || '') + '</div><div class="muted small" style="margin-top:3px"><i>"' + esc(c.quote.slice(0, 220)) + '"</i></div></td><td>' + (c.verified ? '<span class="vf y">quote found</span>' : '<span class="vf n">not verified</span>') + '</td><td>' + (byType[c.type] ? '<span class="sev sev-High">' + byType[c.type] + '</span>' : '<span class="muted small">-</span>') + '</td></tr>').join('') + '</table></div>' +
    '<p class="small muted" style="margin-top:10px">Essential clauses checked: ' + Object.entries(r.present).filter(([t]) => ['payment', 'termination', 'liability', 'confidentiality', 'ip', 'governing_law', 'dispute_resolution', 'deposit', 'notice', 'term'].includes(t)).map(([t, v]) => (v ? '' : 'missing: ') + (NAMES[t] || t)).join(' · ') + '</p></div>';
  h += '<p class="small muted">' + r.masked + ' personal numbers or addresses masked before AI · engine: ' + esc(r.engine) + ' · ' + esc(r.seconds) + ' s · not legal advice</p>';
  $('#out2').innerHTML = h;
  document.querySelectorAll('.cp').forEach(b => b.onclick = () => copyText(red[+b.dataset.i].suggested, b));
  $('#cpe').onclick = () => copyText('Subject: ' + r.email.subject + '\n\n' + r.email.body, $('#cpe'));
  $('#dl').onclick = () => download('contract-review.txt', report(r));
}
"""


def contract_html(api, repo):
    return page("AI Contract Review & Risk Flagger · live n8n demo · Saizul Amin",
                "Live n8n demo: paste a contract in English or Bangla and get a risk score, flagged clauses, safer wording and a negotiation email. Rules in code, free AI explanations. Not legal advice.",
                CONTRACT_CSS, CONTRACT_BODY, CONTRACT_JS.replace("__API__", api).replace("__S1__", _json.dumps(SAMPLE_CONTRACT)).replace("__S2__", _json.dumps(SAMPLE_RENTAL_BN, ensure_ascii=False)), repo)


# ------------------------------------------------------------------------------------------------
# E2 · AI Dues Collection & Payment Reminder Agent
# ------------------------------------------------------------------------------------------------
DUES_CSS = r"""
.grid{grid-template-columns:420px 1fr}
.grid>*{min-width:0}
@media(max-width:980px){.grid{grid-template-columns:1fr}}
.btns button{white-space:nowrap}
textarea#csv{min-height:330px;font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:11px;white-space:pre;overflow-x:auto}
.stg{display:inline-block;padding:3px 9px;border-radius:999px;font-size:11.5px;font-weight:650;white-space:nowrap;background:var(--b);color:var(--f)}
.lv{font-weight:700}
.kpi .v{font-size:24px;white-space:nowrap}
.dtwo{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:14px}@media(max-width:760px){.dtwo{grid-template-columns:1fr}}
.ab{display:flex;flex-direction:column;gap:12px;margin-top:6px}.abr{display:grid;grid-template-columns:92px minmax(0,1fr) 118px;gap:10px;align-items:center}
.abl{font-size:13px;color:var(--ink2)}.abt{height:22px;background:#f1f4f9;border-radius:7px;overflow:hidden;display:block}.abt i{display:block;height:100%;border-radius:7px}
.abv{display:flex;flex-direction:column;font-size:13px;line-height:1.2;text-align:right}.abv small{color:var(--mute);font-size:11px}
.mini i{display:block;height:100%}
.chips{display:flex;gap:6px;flex-wrap:wrap;margin:4px 0 12px}
.chips button.on{background:var(--ink);color:#fff;border-color:var(--ink)}
.msg{white-space:pre-wrap;background:#fff;border:1px solid #dfe8fb;border-radius:12px;padding:10px 12px;font-size:13px;line-height:1.55;margin-top:6px;color:var(--ink2)}
.sms{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12.5px}
.board{display:grid;grid-template-columns:repeat(6,minmax(170px,1fr));gap:10px;overflow-x:auto;padding-bottom:6px}
.day{background:#f5f7fb;border:1px solid var(--line);border-radius:16px;padding:10px;min-height:120px}
.day h4{margin:2px 4px 8px;font-size:12px;text-transform:uppercase;letter-spacing:.05em;color:var(--mute)}
.act{background:#fff;border:1px solid var(--line);border-left:4px solid var(--c);border-radius:12px;padding:8px 10px;margin:7px 0;font-size:12.5px;line-height:1.4}
.act b{color:var(--ink)}.act .t{font-size:10.5px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--c)}
.why{font-size:11.5px;color:var(--mute);margin-top:3px}
td.num,th.num{text-align:right;white-space:nowrap}
.mini{display:flex;height:8px;border-radius:999px;overflow:hidden;background:#eef1f6;min-width:90px}
"""

DUES_BODY = r"""<div class="wrap">
<div class="top"><span class="kick">LIVE n8n DEMO · 5 CONNECTED WORKFLOWS</span><span class="brand">by <a href="https://saizul.com/" target="_blank" rel="noopener">Saizul Amin</a></span></div>
<h1>AI Dues Collection &amp; Payment Reminder Agent</h1>
<p class="lead">Paste your customer ledger as CSV. n8n ages every open invoice into 0-30, 31-60, 61-90 and 90+ day buckets, scores each customer and picks a reminder stage in code, writes polite-to-firm WhatsApp, SMS and email reminders in Bangla or English, plans a 7-day call and visit schedule for Saturday to Thursday and forecasts how much cash will come in.</p>
<p class="bn">বাকির খাতা (CSV) দিন: কার কত টাকা কতদিন বাকি, কাকে আগে ফোন বা ভিজিট করবেন, বাংলায় বিনয়ী থেকে কড়া রিমাইন্ডার, আর আগামী সপ্তাহে কত টাকা আদায় হতে পারে। হিসাব কোডে হয়; AI কারও নাম, ফোন বা টাকার অঙ্ক দেখে না।</p>
<div class="flow"><span>Ledger CSV in</span><i>→</i><span>SW1 · Ageing, risk score, stage (code)</span><i>→</i><span class="ai">SW2 · Reminder templates (AI) filled by code + SMS</span><i>→</i><span>SW3 · 7-day plan, cash forecast (code) + owner summary</span><i>→</i><span>Dashboard</span></div>
<div class="grid">
<div class="glass panel">
<label for="biz">Your business name (fictional)</label><input id="biz" value="Karwan Bazar Wholesale" maxlength="60">
<div class="row2"><div><label for="asof">As of</label><input id="asof" type="date"></div><div><label for="lang">Reminders in</label><select id="lang"><option>Bangla</option><option>English</option></select></div></div>
<label for="csv">Customer ledger (CSV)</label><textarea id="csv" spellcheck="false" placeholder="customer_id,customer,area,phone,invoice_no,invoice_date,due_date,amount,paid,last_payment_date,promised_date,promised_amount,channel"></textarea>
<div class="hint">One row per invoice. Columns: <b>customer_id, customer, area, phone, invoice_no, invoice_date, due_date, amount, paid</b>, optional <b>last_payment_date, promised_date, promised_amount, channel</b>. Dates YYYY-MM-DD or DD/MM/YYYY. Up to 400 invoices and 80 customers.</div>
<div class="btns"><button id="go" class="primary">Plan collections</button><button id="sample">Load sample</button><button id="clear">Clear</button></div>
</div>
<div id="out"><div class="glass empty"><b>Your collection dashboard appears here</b>Load the sample (18 invoices of 14 fictional Dhaka shops buying from a wholesaler, with partial payments and broken promises) or paste your own ledger, then press Plan collections.</div></div>
</div>
<div id="out2" style="margin-top:6px"></div>
__FOOT__
</div>"""

DUES_JS = r"""
const API = '__API__';
const SAMPLE = __SAMPLE__, REF = '__REF__';
const today = () => new Date(Date.now() + 6 * 3600e3).toISOString().slice(0, 10);
$('#asof').value = today();
$('#sample').onclick = () => { const sh = Date.parse(today() + 'T00:00:00Z') - Date.parse(REF + 'T00:00:00Z');
  $('#csv').value = SAMPLE.replace(/\d{4}-\d{2}-\d{2}/g, d => new Date(Date.parse(d + 'T00:00:00Z') + sh).toISOString().slice(0, 10)); $('#asof').value = today(); $('#biz').value = 'Karwan Bazar Wholesale'; };
$('#clear').onclick = () => { $('#csv').value = ''; };
const ST = { 'Due soon': ['#e8f0ff', '#1d4fb8'], 'Friendly': ['#e6f6ec', '#17733f'], 'Reminder': ['#fff3dc', '#8a5a00'], 'Firm': ['#ffe9d6', '#a14b00'], 'Final notice': ['#fde8e9', '#a8262b'], 'Promise follow-up': ['#efeaff', '#5b3cc4'], 'Broken promise': ['#2b1d3d', '#ffffff'], 'Not due': ['#eef1f6', '#4d5b70'] };
const BC = { 'Not due': '#9fb8d9', '1-30': '#22a45d', '31-60': '#e6a019', '61-90': '#f07c2c', '90+': '#e0484e' };
const LC = { High: '#d93a3f', Medium: '#c27c0e', Low: '#1f9d55' };
const TC = { Visit: '#5e5ce6', Call: '#0a84ff', Message: '#22a45d' };
const tk = v => 'BDT ' + Math.round(v).toLocaleString('en-IN');
const kf = v => v >= 100000 ? (v / 100000).toFixed(v >= 1000000 ? 1 : 2).replace(/\.?0+$/, '') + ' lakh' : Math.round(v / 1000) + 'k';
const dm = s => { const d = new Date(s + 'T00:00:00Z'); return d.getUTCDate() + ' ' + ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][d.getUTCMonth()]; };
const stg = s => '<span class="stg" style="--b:' + (ST[s] || ST['Not due'])[0] + ';--f:' + (ST[s] || ST['Not due'])[1] + '">' + esc(s) + '</span>';
let R = null, SEL = 0;
$('#go').onclick = async () => {
  const btn = $('#go'); btn.disabled = true; btn.textContent = 'Planning…'; $('#out2').innerHTML = '';
  const timer = runSteps(['Reading the ledger and dates', 'SW1 · Ageing buckets, risk score and stage (code)', 'SW2 · AI writes reminder templates per stage (no customer data)', 'SW2 · Code fills amounts, invoices, links and SMS', 'SW3 · 7-day plan and cash forecast (code)', 'SW3 · Owner summary']);
  try { const j = await callApi(API, { business: $('#biz').value, as_of: $('#asof').value, language: $('#lang').value, csv: $('#csv').value }); clearInterval(timer); R = j.result; SEL = 0; render(R); }
  catch (e) { clearInterval(timer); $('#out').innerHTML = '<div class="err">' + esc(e.message) + '</div>'; }
  btn.disabled = false; btn.textContent = 'Plan collections';
};
function ageBars(a){
  const mx = Math.max(1, ...a.buckets.map(b => b.amount));
  return '<div class="ab">' + a.buckets.map(b => '<div class="abr"><span class="abl">' + (b.bucket === 'Not due' ? 'Not yet due' : b.bucket + ' days') + '</span><span class="abt"><i style="width:' + Math.max(b.amount ? 2 : 0, 100 * b.amount / mx) + '%;background:' + BC[b.bucket] + '"></i></span><span class="abv"><b>' + tk(b.amount) + '</b><small>' + b.customers + ' customer' + (b.customers === 1 ? '' : 's') + '</small></span></div>').join('') + '</div>';
}
function cashChart(p){
  const W = 720, Hh = 230, pl = 64, pb = 44, pt = 14, n = p.weeks.length, mx = Math.max(1, ...p.weeks.map(w => Math.max(w.expected, w.falling_due))) * 1.15, bw = (W - pl - 20) / n;
  const Y = v => pt + (1 - v / mx) * (Hh - pt - pb);
  let s = '<svg viewBox="0 0 ' + W + ' ' + Hh + '" width="100%" role="img" aria-label="Expected collections per week">';
  for (let k = 0; k <= 4; k++) { const v = mx * k / 4; s += '<line x1="' + pl + '" x2="' + (W - 10) + '" y1="' + Y(v) + '" y2="' + Y(v) + '" stroke="#eef1f6"/><text x="' + (pl - 8) + '" y="' + (Y(v) + 4) + '" font-size="10.5" fill="#8a97aa" text-anchor="end">' + kf(v) + '</text>'; }
  p.weeks.forEach((w, i) => { const x = pl + i * bw + bw * 0.18, ww = bw * 0.3;
    s += '<rect x="' + x + '" y="' + Y(w.expected) + '" width="' + ww + '" height="' + (Y(0) - Y(w.expected)) + '" rx="6" fill="#0a84ff"/>';
    s += '<rect x="' + (x + ww + 6) + '" y="' + Y(w.falling_due) + '" width="' + ww + '" height="' + (Y(0) - Y(w.falling_due)) + '" rx="6" fill="#c9d6ea"/>';
    s += '<text x="' + (x + ww / 2) + '" y="' + (Y(w.expected) - 6) + '" font-size="11" fill="#0f1b2d" text-anchor="middle" font-weight="650">' + kf(w.expected) + '</text>';
    s += '<text x="' + (x + ww + 3) + '" y="' + (Hh - 24) + '" font-size="11.5" fill="#2b3a52" text-anchor="middle">Week ' + w.week + '</text><text x="' + (x + ww + 3) + '" y="' + (Hh - 9) + '" font-size="10.5" fill="#8a97aa" text-anchor="middle">' + dm(w.from) + ' to ' + dm(w.to) + '</text>'; });
  return s + '</svg><div class="legend" style="display:flex;gap:16px;font-size:12px;color:#5b6b80;margin-top:4px"><span><span style="display:inline-block;width:10px;height:10px;border-radius:3px;background:#0a84ff;margin-right:6px"></span>Expected collections</span><span><span style="display:inline-block;width:10px;height:10px;border-radius:3px;background:#c9d6ea;margin-right:6px"></span>New invoices falling due</span></div>';
}
function csvOf(rows){ const q = v => '"' + String(v ?? '').replace(/"/g, '""') + '"'; return rows.map(r => r.map(q).join(',')).join('\n'); }
function download(name, text){ const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob(['\ufeff' + text], { type: 'text/csv;charset=utf-8' })); a.download = name; document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 500); }
function msgCard(){
  const m = R.messages[SEL]; if (!m) return '<p class="muted">No reminders needed.</p>';
  return '<div class="two"><div><b class="small">WhatsApp</b><div class="msg">' + esc(m.whatsapp) + '</div><div class="btns" style="margin-top:6px"><button class="sm" id="cpw">Copy WhatsApp text</button><a class="small" style="align-self:center" href="https://wa.me/?text=' + encodeURIComponent(m.whatsapp) + '" target="_blank" rel="noopener">Open in WhatsApp</a></div>' +
    '<b class="small" style="display:block;margin-top:12px">SMS · ' + m.sms_chars + ' characters · ' + m.sms_segments + ' segment' + (m.sms_segments > 1 ? 's' : '') + (m.sms_unicode ? ' (Bangla Unicode, 70 per segment)' : ' (GSM, 160 per segment)') + '</b><div class="msg sms">' + esc(m.sms) + '</div>' +
    '<b class="small" style="display:block;margin-top:12px">Call script note</b><div class="msg">' + esc(m.call_note) + '</div></div>' +
    '<div><b class="small">Email</b><div class="msg">' + esc('Subject: ' + m.email_subject + '\n\n' + m.email_body) + '</div><button class="sm" id="cpm" style="margin-top:6px">Copy email</button>' + (m.template_from_ai ? '' : '<div class="why">Tested template used for this stage (the AI text did not pass the checks).</div>') + '</div></div>';
}
function bindMsg(){ const m = R.messages[SEL]; if (!m) return; $('#cpw').onclick = () => copyText(m.whatsapp, $('#cpw')); $('#cpm').onclick = () => copyText('Subject: ' + m.email_subject + '\n\n' + m.email_body, $('#cpm'));
  document.querySelectorAll('.mc').forEach(b => b.onclick = () => { SEL = +b.dataset.i; document.querySelectorAll('.mc').forEach(x => x.classList.toggle('on', x === b)); $('#mbox').innerHTML = msgCard(); bindMsg(); }); }
function render(r){
  const a = r.ageing, p = r.plan;
  const lv = { High: r.customers.filter(c => c.level === 'High').length, Medium: r.customers.filter(c => c.level === 'Medium').length, Low: r.customers.filter(c => c.level === 'Low').length };
  let h = '<div class="kpis"><div class="kpi"><div class="v">' + kf(a.total) + '</div><div class="l">Total dues, BDT</div></div><div class="kpi"><div class="v" style="color:#c27c0e">' + a.overdue_pct + '%</div><div class="l">Overdue</div></div>' +
    '<div class="kpi"><div class="v" style="color:#d93a3f">' + kf(a.over90) + '</div><div class="l">Over 90 days, BDT</div></div><div class="kpi"><div class="v" style="color:#1f9d55">' + kf(p.expected_7d) + '</div><div class="l">Expected in 7 days</div></div></div>';
  h += '<div class="card"><h3>Owner summary <small>' + esc(r.business) + ' · as of ' + esc(dm(r.as_of)) + ' · ' + a.customers + ' customers · ' + a.invoices + ' open invoices</small></h3><p style="margin:0 0 8px;line-height:1.65">' + esc(r.owner.summary) + '</p><ul class="clean">' + r.owner.actions.map(x => '<li><b>' + esc(x.action) + '</b> <span class="muted">' + esc(x.why) + '</span></li>').join('') + '</ul></div>';
  h += '<div class="dtwo"><div class="card"><h3>Ageing <small>outstanding by days overdue</small></h3>' + ageBars(a) + '</div><div class="card"><h3>Customer risk <small>score in code, explainable</small></h3><div style="display:flex;gap:18px;align-items:center;flex-wrap:wrap">' + donut([{ l: 'High', v: lv.High, c: '#e0484e' }, { l: 'Medium', v: lv.Medium, c: '#e6a019' }, { l: 'Low', v: lv.Low, c: '#22a45d' }], 150) + legend([{ l: 'High risk', v: lv.High, c: '#e0484e' }, { l: 'Medium', v: lv.Medium, c: '#e6a019' }, { l: 'Low', v: lv.Low, c: '#22a45d' }]) + '</div>' +
    '<p class="small muted" style="margin:10px 0 0">' + a.broken + ' broken promise' + (a.broken === 1 ? '' : 's') + ' · ' + a.promises + ' promise' + (a.promises === 1 ? '' : 's') + ' due this week · ' + p.visits + ' visits and ' + p.calls + ' calls planned</p></div></div>';
  $('#out').innerHTML = h; h = '';
  h += '<div class="card"><h3>Customers by priority <small>priority = risk score x size of the balance</small></h3><div style="text-align:right;margin:-4px 0 8px"><button class="sm" id="dla">Download ageing CSV</button></div><div class="tbl"><table><tr><th>Customer</th><th class="num">Due</th><th>Age mix</th><th class="num">Oldest</th><th>Risk</th><th>Stage</th><th>Promise</th></tr>' +
    r.customers.map(c => '<tr><td style="min-width:170px"><b>' + esc(c.name) + '</b><div class="muted small">' + esc(c.area) + ' · ' + c.invoices.length + ' invoice' + (c.invoices.length > 1 ? 's' : '') + ' · ' + esc(c.channel) + '</div></td><td class="num"><b>' + tk(c.total) + '</b></td><td><div class="mini">' + Object.entries(c.buckets).filter(([, v]) => v).map(([b, v]) => '<i style="width:' + (100 * v / c.total) + '%;background:' + BC[b] + '"></i>').join('') + '</div></td><td class="num">' + (c.oldest > 0 ? c.oldest + ' d' : '-') + '</td>' +
      '<td><span class="lv" style="color:' + LC[c.level] + '">' + c.risk + ' ' + c.level + '</span><div class="why">' + esc(c.risk_why.slice(0, 3).join('; ')) + '</div></td><td>' + stg(c.stage) + '</td><td class="small">' + (c.promise ? esc(c.promise.status) + '<div class="muted">' + esc(dm(c.promise.date)) + (c.promise.amount ? ' · ' + tk(c.promise.amount) : '') + '</div>' : '<span class="muted">-</span>') + '</td></tr>').join('') + '</table></div></div>';
  h += '<div class="card"><h3>Reminders <small>' + r.messages.length + ' customers · AI writes one template per stage without seeing any customer data; code fills the facts</small></h3><div class="chips">' + r.messages.map((m, i) => '<button class="sm mc' + (i === SEL ? ' on' : '') + '" data-i="' + i + '">' + esc(m.name) + '</button>').join('') + '</div><div id="mbox">' + msgCard() + '</div></div>';
  h += '<div class="card"><h3>7-day collection plan <small>Saturday to Thursday · ' + p.visits + ' visits grouped by area · ' + p.calls + ' calls · ' + p.messages + ' WhatsApp + SMS' + (p.offs.length ? ' · off: ' + esc(p.offs.map(o => dm(o.date) + ' ' + o.why).join(', ')) : '') + '</small></h3><div style="text-align:right;margin:-4px 0 8px"><button class="sm" id="dls">Download call list CSV</button></div><div class="board">' +
    p.schedule.map(d => '<div class="day"><h4>' + esc(d.day.slice(0, 3) + ' ' + dm(d.date)) + ' · ' + d.items.length + '</h4>' + d.items.map(x => '<div class="act" style="--c:' + TC[x.type] + '"><div class="t">' + x.type + ' · ' + esc(x.area) + '</div><b>' + esc(x.name) + '</b><div>' + tk(x.amount) + ' · ' + esc(x.stage) + '</div><div class="why">' + esc(x.goal) + '</div></div>').join('') + '</div>').join('') + '</div></div>';
  h += '<div class="card"><h3>Cash-flow forecast <small>next 4 weeks · ' + tk(p.expected_28d) + ' expected (' + p.collect_pct + '% of all dues) · each balance x a collection probability by stage and risk</small></h3>' + cashChart(p) + '</div>';
  h += '<p class="small muted">' + (r.shifted ? 'Sample dates moved to today · ' : '') + (r.msg_guards.length ? 'Tested templates used for: ' + esc(r.msg_guards.join(', ')) + ' · ' : '') + 'engine: ' + esc(r.engine) + ' · ' + esc(r.seconds) + ' s</p>';
  $('#out2').innerHTML = h;
  bindMsg();
  $('#dla').onclick = () => download('ageing-' + r.as_of + '.csv', csvOf([['Customer ID', 'Customer', 'Area', 'Phone', 'Total due (BDT)', 'Not due', '1-30', '31-60', '61-90', '90+', 'Oldest days', 'Risk', 'Level', 'Stage', 'Promise date', 'Promise status']].concat(r.customers.map(c => [c.cid, c.name, c.area, c.phone, c.total, c.buckets['Not due'], c.buckets['1-30'], c.buckets['31-60'], c.buckets['61-90'], c.buckets['90+'], c.oldest, c.risk, c.level, c.stage, c.promise ? c.promise.date : '', c.promise ? c.promise.status : '']))));
  $('#dls').onclick = () => download('collection-plan-' + r.as_of + '.csv', csvOf([['Date', 'Day', 'Action', 'Customer', 'Area', 'Phone', 'Amount (BDT)', 'Stage', 'Goal']].concat(p.schedule.flatMap(d => d.items.map(x => [d.date, d.day, x.type, x.name, x.area, x.phone, x.amount, x.stage, x.goal])))));
}
"""


def dues_html(api, repo):
    return page("AI Dues Collection & Payment Reminder Agent · live n8n demo · Saizul Amin",
                "Live n8n demo: customer ledger CSV to ageing buckets, risk scores, Bangla and English payment reminders (WhatsApp, SMS, email), a 7-day call and visit plan and a cash-flow forecast.",
                DUES_CSS, DUES_BODY, DUES_JS.replace("__API__", api).replace("__SAMPLE__", _json.dumps(SAMPLE_LEDGER)).replace("__REF__", SAMPLE_REF), repo)

#!/usr/bin/env python3
"""Fork-E multi-workflow case studies for saizul.com (FREE models only, fictional sample data only).
 contract · AI Contract Review & Risk Flagger               (szCsCntr*)
 dues     · AI Dues Collection & Payment Reminder Agent      (szCsDues*)
Each project = 5 workflows:
  main      GET /webhook/<path> (custom web UI) + POST /webhook/<path>-api (JSON API) + sub-trigger for the form entry
  3 subs    called with Execute Workflow
  form      public n8n form /form/demo-<path> (a Form Trigger cannot share a workflow with Respond to Webhook nodes)
Shared helpers (ai_sub, code_sub, multi_main, form_entry) come from projects_c.py.
Usage: SZ_OUT=outdir python3 projects_e.py [contract dues]
"""
import sys, json
from szlib import *
from projects_c import ai_sub, code_sub, multi_main, form_entry, arch_note, MONEY_STRIP, HOLIDAYS
import ui_e

N8N_URL = "https://n8n.saizul.com"
GH = "https://github.com/saizul/"
REPO_CONTRACT = "n8n-ai-contract-review-risk-flagger"
REPO_DUES = "n8n-ai-dues-collection-payment-reminder"

EMOJI_JS = r"""const EMOJI = /[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}\u{1F000}-\u{1F2FF}\u{FE0F}]/gu;
"""

# ============================================================================================
# E1 · AI Contract Review & Risk Flagger
# ============================================================================================
CONTRACT_LIB = r"""
const BND = s => String(s).replace(/\d/g, d => '০১২৩৪৫৬৭৮৯'[d]);
const BN2 = s => String(s ?? '').replace(/[০-৯]/g, d => '০১২৩৪৫৬৭৮৯'.indexOf(d));
const norm = s => BN2(s).toLowerCase().replace(/[^\p{L}\p{N}\p{M}]+/gu, ' ').trim();
const KW = {
  term: /\b(term of|commenc|period of|duration|valid (for|until)|effective (date|from))|মেয়াদ/i,
  payment: /\b(payment|fees?|invoice|price|rent|consideration|remuneration)\b|ভাড়া|পরিশোধ|টাকা/i,
  late_fee: /\b(late (payment|fee)|overdue|interest|penalt)|বিলম্ব|জরিমানা/i,
  termination: /\b(terminat|cancel)|বাতিল|বাসা ছাড়|ছেড়ে দিতে|উচ্ছেদ|চুক্তি শেষ/i,
  notice: /\bnotice\b|নোটিশ/i,
  liability: /\b(liabilit|liable)|দায়ী|ক্ষতির দায়/i,
  indemnity: /\bindemnif|hold harmless|ক্ষতিপূরণ/i,
  ip: /intellectual property|copyright|\bownership of (the )?(work|deliverables|source code)|মেধাস্বত্ব/i,
  confidentiality: /confidential|non-disclosure|গোপনীয়/i,
  non_compete: /non-?compete|non-?solicit|competitor|competing business|প্রতিযোগী/i,
  governing_law: /governing law|governed by|laws of|প্রচলিত আইন|আইন অনুযায়ী/i,
  dispute_resolution: /arbitrat|dispute|\bcourts?\b|আদালত|সালিশ|বিরোধ|বিবাদ/i,
  auto_renewal: /automatic(ally)? renew|auto-?renew|deemed (to be )?renewed|স্বয়ংক্রিয়ভাবে/i,
  deposit: /\badvance\b|security deposit|অগ্রিম|জামানত/i,
  force_majeure: /force majeure|act of god|দৈব দুর্বিপাক|প্রাকৃতিক দুর্যোগ/i,
};
const KW_ORDER = ['auto_renewal', 'late_fee', 'termination', 'liability', 'indemnity', 'ip', 'confidentiality', 'non_compete', 'governing_law', 'dispute_resolution', 'deposit', 'force_majeure', 'payment', 'notice', 'term'];
const NAMES = { parties: 'Parties', term: 'Contract period', payment: 'Payment terms', late_fee: 'Late payment / penalty', termination: 'Termination (how to end it)', notice: 'Notice period',
  liability: 'Limitation of liability', indemnity: 'Indemnity', ip: 'Ownership of the work (IP)', confidentiality: 'Confidentiality', non_compete: 'Non-compete', governing_law: 'Governing law',
  dispute_resolution: 'Dispute resolution', auto_renewal: 'Automatic renewal', deposit: 'Advance / security deposit', force_majeure: 'Force majeure', other: 'Other' };
const HEAD_RE = /^\s*((clause|article|section)\s+\d+|\d+(\.\d+)*[.)]?\s|[০-৯]+(\.[০-৯]+)*[.)।]?\s|ধারা\s*[০-৯\d]+)/i;
const splitParas = t => { const out = []; let cur = '';
  for (const l of String(t).split(/\n/)) { if (!l.trim()) { if (cur.trim()) out.push(cur.trim()); cur = ''; continue; }
    if (HEAD_RE.test(l) && cur.trim()) { out.push(cur.trim()); cur = l; } else cur += (cur ? '\n' : '') + l; }
  if (cur.trim()) out.push(cur.trim()); return out.filter(p => p.length > 15); };
const ROLE_NAME = { provider: 'service provider', client: 'client', landlord: 'landlord', tenant: 'tenant', employer: 'employer', employee: 'employee', unsure: 'party' };
const CT_NAME = { service: 'service agreement', rental: 'rental / lease deed', nda: 'non-disclosure agreement', supply: 'supply / sales agreement', employment: 'employment / consultancy agreement', other: 'contract' };
"""

CONTRACT_START = r"""
const raw = String(pick(f, 'contract', 'Contract text') || '').replace(/\r/g, '').trim();
if (raw.length < 300) throw new Error('Please paste the contract text (at least a few clauses) or press Load sample.');
if (raw.length > 30000) throw new Error('The contract is too long for this free demo (max about 30,000 characters). Please paste the main clauses only.');
let text = raw, masked = 0;
const M = (re, tag) => { text = text.replace(re, () => { masked++; return tag; }); };
M(/[\w.+-]+@[\w-]+(\.[\w-]+)+/g, '[email]');
M(/(NID|National ID|জাতীয় পরিচয়পত্র|এনআইডি)(\s*(No\.?|নং|number|নম্বর))?\s*[:：-]?\s*[\d০-৯]{10,17}/gi, '[NID number]');
M(/(A\/C|Account|Acct\.?|হিসাব)(\s*(No\.?|নং|number|নম্বর))?\s*[:：-]?\s*[\d০-৯][\d০-৯\s-]{6,22}[\d০-৯]/gi, '[bank account]');
M(/(?<![\d])(?:\+?88)?01[3-9]\d{2}[\s-]?\d{3}[\s-]?\d{3}(?![\d])/g, '[phone]');
M(/(?:\+?৮৮)?০১[৩-৯][০-৯]{2}[\s-]?[০-৯]{3}[\s-]?[০-৯]{3}/g, '[phone]');
M(/(?<![\d,.])\d{12,19}(?![\d,.])/g, '[number]');
const rr = String(pick(f, 'role', 'Your side in this contract') || '').toLowerCase();
const role = /provid|vendor|contractor|consult|supplier|agency|seller/.test(rr) ? 'provider' : /tenant|ভাড়াটিয়া/.test(rr) ? 'tenant' : /landlord|বাড়িওয়ালা/.test(rr) ? 'landlord'
  : /employee/.test(rr) ? 'employee' : /employer/.test(rr) ? 'employer' : /client|buyer|customer/.test(rr) ? 'client' : 'unsure';
const ct = String(pick(f, 'ctype', 'Contract type') || '').toLowerCase();
let ctype = /rent|lease|ভাড়া/.test(ct) ? 'rental' : /nda|non-disclosure/.test(ct) ? 'nda' : /supply|sale/.test(ct) ? 'supply' : /employ|consultan/.test(ct) ? 'employment' : /service/.test(ct) ? 'service' : /other/.test(ct) ? 'other' : '';
if (!ctype) ctype = /\b(tenant|landlord|lessee|lessor)\b|ভাড়াটিয়া|বাড়িওয়ালা/i.test(text) ? 'rental' : /non-disclosure|confidentiality agreement/i.test(text) ? 'nda'
  : /\b(goods|purchase order|supply of)\b/i.test(text) ? 'supply' : /\b(employee|salary|employment)\b/i.test(text) ? 'employment' : 'service';
const language = /bang|বাংলা/i.test(pick(f, 'language', 'Explain in')) ? 'Bangla' : 'English';
const contract_bn = (text.match(/[\u0980-\u09FF]/g) || []).length > text.length * 0.25;
const company = clip(String(pick(f, 'company', 'Your name or company (fictional, optional)') || '').replace(/[<>]/g, '').trim(), 80);
return [{ json: { ctx: { ok: true, via, t0, text, raw_len: raw.length, masked, role, ctype, language, contract_bn, company, models: [] } } }];
"""

EXTRACT_BRIEF = CONTRACT_LIB + r"""
const TYPES = ['parties', 'term', 'payment', 'late_fee', 'termination', 'notice', 'liability', 'indemnity', 'ip', 'confidentiality', 'non_compete', 'governing_law', 'dispute_resolution', 'auto_renewal', 'deposit', 'force_majeure', 'other'];
const L = ctx.language === 'Bangla' ? 'Bangla in Bengali script' : 'plain English';
""" + gbody(
    "`You are a careful contract analyst in Bangladesh. Split the contract below into its clauses and classify each one. The contract may be in English or Bangla.\\nRules: never invent text that is not in the contract. quote = 8 to 30 words copied EXACTLY from the clause, in the original language and script, without changing a word. ref = the clause number or heading exactly as written (for example \\\"7\\\", \\\"7.2\\\", \\\"ধারা ৫\\\"), or \\\"\\\" if none. type = one of: ${TYPES.join(', ')}. summary = one short sentence in ${L} saying what the clause means for the parties. Personal data was replaced with tags like [phone]; keep the tags.\\nReturn: clauses [{ref, title, type, quote, summary}] (one item per clause, in order, at most 30), parties [{name, role (provider, client, landlord, tenant, employer, employee or other)}], key_terms {start_date, duration, price_or_rent, payment_due, notice_period, governing_law, disputes} where each value is a short phrase copied from the contract, or \\\"\\\" when the contract does not say.\\nContract:\\n\\\"\\\"\\\"${ctx.text}\\\"\\\"\\\"`",
    schema=S({"clauses": LIST({"ref": STR, "title": STR, "type": STR, "quote": STR, "summary": STR}), "parties": LIST({"name": STR, "role": STR}),
              "key_terms": S({"start_date": STR, "duration": STR, "price_or_rent": STR, "payment_due": STR, "notice_period": STR, "governing_law": STR, "disputes": STR})}),
    temp=0.1, max_tokens=7000)

EXTRACT_PARSE = CONTRACT_LIB + r"""
if (r && r.error && !r.choices) ctx.models[ctx.models.length - 1] = 'rule-based fallback (free AI busy)';
const g = (r && r.error && !r.choices ? null : gjson(r)) || {};
const TYPES = ['parties', 'term', 'payment', 'late_fee', 'termination', 'notice', 'liability', 'indemnity', 'ip', 'confidentiality', 'non_compete', 'governing_law', 'dispute_resolution', 'auto_renewal', 'deposit', 'force_majeure', 'other'];
const full = ' ' + norm(ctx.text) + ' ';
const verify = q => { const n = norm(q); if (n.length < 10) return false; if (full.includes(n)) return true; const w = n.split(' '); if (w.length < 5) return false;
  let hit = 0, tot = 0; for (let i = 0; i + 5 <= w.length; i += 2) { tot++; if (full.includes(' ' + w.slice(i, i + 5).join(' ') + ' ')) hit++; } return tot > 0 && hit / tot >= 0.6; };
const paras = splitParas(ctx.text);
const paraOf = q => { const w = norm(q).split(' '); for (let k = 0; k + 4 <= Math.max(4, w.length); k += 2) { const n = w.slice(k, k + 4).join(' '); const p = paras.find(p => (' ' + norm(p) + ' ').includes(' ' + n + ' ')); if (p) return p; } return ''; };
let clauses = []; const seen = new Set();
for (const c of arr(g.clauses).slice(0, 40)) {
  let type = String(c.type || '').toLowerCase().trim().replace(/[\s-]+/g, '_'); if (!TYPES.includes(type)) type = 'other';
  const quote = clip(String(c.quote || '').replace(/\s+/g, ' ').trim(), 400), ref = clip(String(c.ref || '').trim(), 30);
  const key = type + '|' + norm(quote).slice(0, 60); if (!quote || seen.has(key)) continue; seen.add(key);
  const ok = verify(quote);
  clauses.push({ ref, title: clip(String(c.title || '').trim(), 80) || NAMES[type], type, quote, summary: clip(c.summary, 280), verified: ok, para: ok ? clip(paraOf(quote), 1500) : '' });
}
let source = 'AI, every quote checked against the contract';
if (clauses.filter(c => c.verified).length < 3) {
  source = 'code splitter (the AI answer could not be verified against the text)';
  clauses = paras.slice(0, 30).map((p, i) => { const type = KW_ORDER.find(k => KW[k].test(p)) || (i === 0 ? 'parties' : 'other');
    const m = p.match(/^\s*((clause|article|section)\s+\d+|\d+(\.\d+)*|[০-৯]+(\.[০-৯]+)*|ধারা\s*[০-৯\d]+)/i);
    return { ref: m ? m[1] : '', title: clip(p.split('\n')[0].replace(HEAD_RE, '').trim(), 70), type, quote: clip(p.replace(/\s+/g, ' '), 240), summary: '', verified: true, para: clip(p, 1500) }; });
}
const present = {};
for (const t of KW_ORDER) present[t] = clauses.some(c => c.type === t && c.verified) ? 'clause' : (KW[t].test(ctx.text) ? 'keyword' : '');
const kt = g.key_terms || {}; const key_terms = {};
for (const k of ['start_date', 'duration', 'price_or_rent', 'payment_due', 'notice_period', 'governing_law', 'disputes']) { const v = clip(String(kt[k] || '').replace(/\s+/g, ' ').trim(), 140); key_terms[k] = v && (v.split(' ').length <= 3 || verify(v)) ? v : ''; }
const parties = arr(g.parties).slice(0, 4).map(p => ({ name: clip(String(p.name || '').trim(), 90), role: clip(String(p.role || '').toLowerCase().trim(), 20) })).filter(p => p.name && norm(p.name).length >= 3 && full.includes(' ' + norm(p.name) + ' '));
if (!clauses.length) throw new Error('No clauses could be read from this text. Please paste a real contract with numbered clauses.');
ctx.clauses = clauses; ctx.present = present; ctx.key_terms = key_terms; ctx.parties = parties; ctx.extract_source = source;
ctx.verified_pct = Math.round(100 * clauses.filter(c => c.verified).length / clauses.length);
"""

RISK_BRIEF = CONTRACT_LIB + r"""
// ---------------- rules engine (code only): every risk has an id, points and the exact wording as evidence
const T = BN2(ctx.text);
const paras = splitParas(T);
const P1 = p => clip(String(p).replace(/\s+/g, ' ').trim(), 420);
const parasOf = t => { const a = ctx.clauses.filter(c => c.type === t && c.para).map(c => BN2(c.para)); const b = paras.filter(p => KW[t].test(p)); const out = []; for (const p of a.concat(b)) if (!out.some(o => norm(o) === norm(p))) out.push(p); return out; };
const refOf = p => { const n = norm(p).slice(0, 70); const c = ctx.clauses.find(c => c.para && norm(BN2(c.para)).slice(0, 70) === n && c.ref); if (c) return c.ref;
  const m = String(p).match(/^\s*((clause|article|section)\s+\d+|\d+(\.\d+)*|ধারা\s*\d+)/i); return m ? m[1] : ''; };
const ROLE = { provider: /\b(service provider|provider|vendor|contractor|consultant|supplier|agency|seller)\b|সেবাদাতা|বিক্রেতা/i,
  client: /\b(client|customer|buyer|purchaser|company)\b|গ্রাহক|ক্রেতা/i, landlord: /\b(landlord|lessor|owner)\b|বাড়িওয়ালা|বাড়ির মালিক|ভাড়াদাতা/i,
  tenant: /\b(tenant|lessee)\b|ভাড়াটিয়া|ভাড়াটে/i, employer: /\bemployer\b|নিয়োগকর্তা/i, employee: /\bemployee\b|কর্মচারী/i };
if (ctx.ctype === 'employment') ROLE.client = /\b(client|customer|buyer|purchaser)\b|গ্রাহক|ক্রেতা/i;
const lastRole = s => { let best = '', pos = -1; for (const [k, re] of Object.entries(ROLE)) { const g2 = new RegExp(re.source, 'gi'); let x; while ((x = g2.exec(s))) { if (x.index >= pos) { pos = x.index; best = k; } } } return best; };
const firstRole = s => { let best = '', pos = 1e9; for (const [k, re] of Object.entries(ROLE)) { const x = String(s).search(re); if (x >= 0 && x < pos) { pos = x; best = k; } } return best; };
const actorOf = (p, verb) => { const m = String(p).match(verb); if (!m) return ''; return lastRole(String(p).slice(Math.max(0, m.index - 150), m.index)) || firstRole(String(p).slice(m.index)); };
const me = ctx.role;
const risks = [];
const add = (id, title, severity, points, type, para, why, favour) => { if (risks.some(r => r.id === id)) return; why = why.charAt(0).toUpperCase() + why.slice(1); risks.push({ id, title, severity, points: favour ? 0 : points, type, ref: para ? refOf(para) : '', evidence: para ? P1(para) : '', why, favour: !!favour }); };
const who = a => a ? 'the ' + ROLE_NAME[a] : 'one party';
// R1 missing essential clauses
const ESS = { service: ['payment', 'termination', 'liability', 'confidentiality', 'ip', 'governing_law', 'dispute_resolution'], rental: ['payment', 'term', 'termination', 'deposit', 'notice', 'dispute_resolution'],
  nda: ['confidentiality', 'term', 'governing_law', 'dispute_resolution'], supply: ['payment', 'liability', 'termination', 'governing_law', 'dispute_resolution'],
  employment: ['payment', 'termination', 'confidentiality', 'notice'], other: ['payment', 'termination', 'governing_law', 'dispute_resolution'] };
for (const t of ESS[ctx.ctype] || ESS.other) if (!ctx.present[t]) { const big = ['payment', 'termination', 'liability'].includes(t);
  add('missing_' + t, 'Missing clause: ' + NAMES[t], big ? 'High' : 'Medium', big ? 10 : 6, t, '', 'The contract has no clause about ' + NAMES[t].toLowerCase() + ', so this point is left open if there is a disagreement.'); }
// R2 one-sided termination + notice gap
const TERM_VERB = /(may|can|shall be entitled to|reserves? the right to|has the right to)\s+(\w+\s+){0,4}?(terminate|cancel|end)|(বাতিল|উচ্ছেদ|চুক্তি শেষ)[^।.]{0,40}(করতে পারবেন|পারবেন)|ছেড়ে দিতে বলতে পারবেন/i;
const ONE_SIDE = /sole discretion|at any time|without (any )?(cause|reason)|without (prior )?notice|for convenience|যেকোনো সময়|কারণ দর্শানো ছাড়া|কোনো কারণ ছাড়া|নোটিশ ছাড়া|ইচ্ছামতো/i;
const MUTUAL = /either party|both parties|each party|উভয় পক্ষ|যেকোনো পক্ষ/i;
const tps = parasOf('termination');
for (const p of tps) { if (!(ONE_SIDE.test(p) && TERM_VERB.test(p) && !MUTUAL.test(p))) continue; const a = actorOf(p, TERM_VERB);
  if (a && a === me) add('one_sided_termination', 'One-sided termination (in your favour)', 'Low', 2, 'termination', p, 'Only ' + who(a) + ' can end the contract quickly. This favours you, but the other side may ask to make it mutual.', true);
  else add('one_sided_termination', 'One-sided termination', 'High', 14, 'termination', p, (a ? 'Only ' + who(a) : 'One party') + ' can end the contract at any time or without a reason, while the other side has no such right.');
  break; }
const NOTICE_RE = /\(?(\d+)\)?\s*(\([^)]{0,25}\)\s*)?(calendar |working |business )?(days?|months?|দিনের|দিন|মাসের|মাস)['’]?\s*(prior |written |advance |আগে |আগেই )?(লিখিত )?(notice|নোটিশ)|notice (?:period )?of \(?(\d+)\)?\s*(\([^)]{0,25}\)\s*)?(days?|months?)/gi;
const notices = [];
for (const p of paras.filter(p => KW.notice.test(p) && (KW.termination.test(p) || /vacate|leave|ছাড়/i.test(p)))) for (const m of p.matchAll(NOTICE_RE)) {
  const n = +(m[1] || m[8]), unit = (m[4] || m[10] || '').toLowerCase(); const days = /month|মাস/.test(unit) ? n * 30 : n;
  const before = p.slice(0, m.index); let a = '', pos = -1; for (const [k, re] of Object.entries(ROLE)) { const g2 = new RegExp(re.source, 'gi'); let x; while ((x = g2.exec(before))) if (x.index >= pos) { pos = x.index; a = k; } }
  notices.push({ days, actor: a, p }); }
if (notices.length >= 2) { const mine = notices.filter(n => n.actor === me), theirs = notices.filter(n => n.actor && n.actor !== me);
  if (mine.length && theirs.length) { const dm = Math.max(...mine.map(n => n.days)), dt = Math.min(...theirs.map(n => n.days));
    if (dm >= dt * 3) add('notice_gap', 'Unequal notice periods', dt <= 7 ? 'High' : 'Medium', dt <= 7 ? 9 : 6, 'notice', theirs[0].p, 'You must give ' + dm + ' days notice, but ' + who(theirs[0].actor) + ' only ' + dt + ' days.'); } }
// R3 unlimited liability
const UNL = /unlimited|without (any )?limit|any and all (losses|damages|claims|costs)|all (losses|damages|claims)|consequential|indirect (loss|damage)|loss of (profit|business)|সকল ক্ষতি|সম্পূর্ণ ক্ষতি|যাবতীয় ক্ষতি/i;
const CAP = /shall not exceed|not exceed|limited to|liability cap|maximum (aggregate )?liability|in no event[^.]{0,80}exceed|aggregate liability|সর্বোচ্চ/i;
const unl = parasOf('liability').concat(parasOf('indemnity')).find(p => UNL.test(p) && !CAP.test(p));
if (unl) { const a = actorOf(unl, /(shall|will|must|agrees? to)\s+(be\s+)?(fully\s+|solely\s+)?(liable|responsible|indemnify|compensate)|দায়ী থাকবেন|ক্ষতিপূরণ দিতে/i);
  if (a && me !== 'unsure' && a !== me) add('unlimited_liability', 'Unlimited liability (carried by the other side)', 'Low', 2, 'liability', unl, who(a) + ' carries liability with no upper limit. This protects you, but expect them to ask for a cap.', true);
  else add('unlimited_liability', 'Unlimited liability', 'High', 15, 'liability', unl, (a ? who(a) : 'One party') + ' is liable for all losses with no cap, including indirect losses. One mistake could cost more than the whole contract is worth.'); }
// R4 late fee / interest / daily penalty
const LATE = /late|overdue|delay|interest|penalt|বিলম্ব|জরিমানা|দেরি/i;
let worst = null;
const rate = (n, u, at) => { const annual = /day|দিন/.test(u) ? n * 365 : /week/.test(u) ? n * 52 : /month|মাস/.test(u) ? n * 12 : n; if (!worst || annual > worst.annual) worst = { annual, n, u, at }; };
for (const m of T.matchAll(/(\d+(?:\.\d+)?)\s*%\s*(per|a|each|of[^.]{0,50}?per|প্রতি)?\s*(calendar\s+)?(month|monthly|day|daily|week|annum|year|মাসে|মাস|দিনে|দিন|বছর)/gi)) {
  if (LATE.test(T.slice(Math.max(0, m.index - 180), m.index + 80))) rate(+m[1], m[4].toLowerCase(), m.index); }
for (const m of T.matchAll(/প্রতি\s*(মাসে|দিনে|বছরে)\s*(\d+(?:\.\d+)?)\s*%/g)) if (LATE.test(T.slice(Math.max(0, m.index - 160), m.index + 80))) rate(+m[2], m[1], m.index);
const flat = T.match(/(\d[\d,]*)\s*(\/-)?\s*(taka|tk\.?|bdt|টাকা)\s*(per|each|প্রতি)?\s*(day|দিন)|(per day|daily|প্রতিদিন|প্রতি দিন)[^.।]{0,40}?(\d[\d,]*)\s*(\/-)?\s*(taka|tk\.?|bdt|টাকা)/i);
const paraAt = i => paras.find(p => { const k = T.indexOf(p); return k >= 0 && k <= i && i < k + p.length; }) || '';
const PAY_VERB = /(shall|will|must|agrees? to)\s+(\w+\s+){0,2}?pay|প্রদান করবেন|দিতে হবে|পরিশোধ করবেন/i;
if (worst && worst.annual > 0) { const p = paraAt(worst.at) || T.slice(Math.max(0, worst.at - 200), worst.at + 120); const a = actorOf(p, PAY_VERB);
  const sev = worst.annual > 36 ? ['High', 10] : worst.annual > 18 ? ['Medium', 6] : ['Low', 2];
  const fav = a && me !== 'unsure' && a !== me;
  add('late_fee', fav ? 'Late penalty paid by the other side' : 'High late-payment penalty', fav ? 'Low' : sev[0], sev[1], 'late_fee', p, worst.n + '% per ' + (/day|দিন/.test(worst.u) ? 'day' : /week/.test(worst.u) ? 'week' : /month|মাস/.test(worst.u) ? 'month' : 'year') + ' is about ' + Math.round(worst.annual) + '% a year' + (a ? ', payable by ' + who(a) : '') + '. Normal business late interest is far lower.', fav); }
else if (flat && LATE.test(T.slice(Math.max(0, flat.index - 160), flat.index + 120))) { const p = paraAt(flat.index); const a = actorOf(p, PAY_VERB); const fav = a && me !== 'unsure' && a !== me;
  add('late_fee', fav ? 'Daily fine paid by the other side' : 'Daily fine for late payment', fav ? 'Low' : 'Medium', 6, 'late_fee', p, 'A fixed fine for every day of delay adds up quickly and has no upper limit' + (a ? ' (payable by ' + who(a) + ')' : '') + '.', fav); }
// R5 automatic renewal
const ar = paras.find(p => KW.auto_renewal.test(p));
if (ar) { let nd = 0; for (const m of ar.matchAll(/\(?(\d+)\)?\s*(\([^)]{0,25}\)\s*)?(days?|দিন)/gi)) nd = Math.max(nd, +m[1]);
  add('auto_renewal', 'Automatic renewal', nd >= 60 ? 'High' : 'Medium', nd >= 60 ? 10 : 7, 'auto_renewal', ar, 'The contract renews by itself' + (nd ? ' unless you cancel ' + nd + ' days ahead' : '') + '. Miss that date and you are locked in for another full term.'); }
// R6 foreign law / one party decides disputes
const gl = parasOf('governing_law').concat(parasOf('dispute_resolution'));
const FOREIGN = /\b(singapore|england|english law|united kingdom|india|indian|dubai|uae|united arab emirates|hong kong|new york|delaware|united states|malaysia|china|thailand)\b/i;
const fp = gl.find(p => FOREIGN.test(p) && !/bangladesh|বাংলাদেশ/i.test(p));
if (fp) add('foreign_law', 'Foreign law or courts', 'Medium', 8, 'governing_law', fp, 'Disputes would be decided under foreign law or in foreign courts (' + (fp.match(FOREIGN) || [''])[0] + '). For a Bangladesh business this is slow and expensive.');
const FINAL = /(decision|determination|সিদ্ধান্ত)[^.।]{0,50}(final|binding|চূড়ান্ত)/i;
const fd = paras.find(p => FINAL.test(p) && !/arbitrat|tribunal|court|আদালত|সালিশ/i.test(p));
if (fd) { const a = actorOf(fd, /(decision|determination|সিদ্ধান্ত)/i);
  if (a && a === me) add('final_decision', 'You decide disputes alone', 'Low', 2, 'dispute_resolution', fd, 'Disputes are settled by your own decision. A court may not accept this, and the other side may reject it.', true);
  else add('final_decision', 'One party decides disputes', 'High', 10, 'dispute_resolution', fd, (a ? 'The ' + ROLE_NAME[a] : 'One party') + ' decides any dispute and that decision is final. There is no neutral arbitrator or court.'); }
// R7 long payment terms (for the side that gets paid)
if (['provider', 'unsure'].includes(me) && ['service', 'supply', 'other'].includes(ctx.ctype)) { let mx = 0, mp = '';
  for (const p of parasOf('payment')) for (const m of p.matchAll(/(within|in|after)\s+(?:[a-z-]+\s+){0,4}?\(?(\d{2,3})\)?\s*(\([^)]*\)\s*)?(calendar |working |business )?days/gi)) if (+m[2] > mx) { mx = +m[2]; mp = p; }
  if (mx > 45) add('payment_days', 'Late payment terms', mx > 75 ? 'High' : 'Medium', mx > 75 ? 9 : 6, 'payment', mp, 'You get paid only ' + mx + ' days after invoicing. That is a long time to fund salaries and costs yourself.'); }
// R8 intellectual property
const ipp = parasOf('ip').find(p => /(vest|belong|assign|transfer|exclusive property|sole property)/i.test(p));
if (ipp && ['provider', 'unsure'].includes(me)) {
  if (/(pre-?existing|background|prior|existing (tools|code|materials|know-how))/i.test(ipp) && !/(excluding|except|other than|does not include|shall not include)/i.test(ipp))
    add('ip_existing', 'Your existing tools and code transfer too', 'Medium', 8, 'ip', ipp, 'Ownership passes to the client including your pre-existing tools, templates and code, so you may not be able to reuse them for other clients.');
  else if (!/(upon|after|on|subject to)\s+(receipt of\s+)?(full |final )?payment/i.test(ipp)) add('ip_before_payment', 'Ownership passes before payment', 'Low', 3, 'ip', ipp, 'The client owns the work even if they never pay the final invoice.'); }
// R9 non-compete
const nc = paras.find(p => KW.non_compete.test(p) && /(shall not|will not|must not|agrees? not to|করতে পারবেন না)/i.test(p));
if (nc) { let months = 0; for (const m of nc.matchAll(/\(?(\d+)\)?\s*(\([^)]*\)\s*)?(months?|years?|মাস|বছর)/gi)) months = Math.max(months, /year|বছর/i.test(m[3]) ? +m[1] * 12 : +m[1]);
  const a = actorOf(nc, /(shall not|will not|must not|agrees? not to)|করতে পারবেন না/i);
  if (!(a && me !== 'unsure' && a !== me)) { if (months > 24) add('non_compete', 'Long non-compete', 'High', 10, 'non_compete', nc, 'You cannot work with similar businesses for ' + months + ' months after the contract ends.');
    else if (months > 12) add('non_compete', 'Long non-compete', 'Medium', 7, 'non_compete', nc, 'You cannot work with similar businesses for ' + months + ' months after the contract ends.');
    else if (!months) add('non_compete', 'Non-compete with no end date', 'Medium', 7, 'non_compete', nc, 'The non-compete has no clear time limit.'); } }
// R10 advance / deposit
for (const p of parasOf('deposit')) { const m = p.match(/(\d+)\s*(\([^)]*\)\s*)?(months?|মাসের)['’]?\s*(rent|ভাড়া)?\s*(as\s+)?(advance|security|অগ্রিম|জামানত)/i) || p.match(/(advance|security deposit|অগ্রিম|জামানত)[^.।]{0,60}?(\d+)\s*(\([^)]*\)\s*)?(months?|মাসের)/i);
  const n = m ? +(/^\d+$/.test(m[1]) ? m[1] : m[2]) : 0; const fav = me === 'landlord';
  if (/(non-?refundable|forfeit|not be refunded|ফেরতযোগ্য নয়|ফেরত দেওয়া হবে না|বাজেয়াপ্ত)/i.test(p)) add('advance_forfeit', fav ? 'Advance can be kept by you' : 'Advance can be forfeited', fav ? 'Low' : 'High', 9, 'deposit', p, 'All or part of the advance is not refundable or can be forfeited, even if there is no damage or unpaid rent.', fav);
  if (n > 3) add('advance', fav ? 'Large advance in your favour' : 'Very large advance', fav ? 'Low' : (n >= 6 ? 'High' : 'Medium'), n >= 6 ? 9 : 7, 'deposit', p, n + ' months of rent or fees are paid in advance. That is a lot of money held by the other side.', fav);
  if (n || /forfeit|ফেরত/i.test(p)) break; }
// R11 one party can change terms
const UNI = /(may|can|reserves? the right to|shall be entitled to)\s+(\w+\s+){0,3}?(change|amend|modify|increase|revise|vary)[^.]{0,90}(at any time|sole discretion|without (prior )?(notice|consent))|(যেকোনো সময়|ইচ্ছামতো|প্রয়োজনে)[^।.]{0,60}(বৃদ্ধি|বাড়াতে|পরিবর্তন)[^।.]{0,25}পারবেন/i;
const up = paras.find(p => UNI.test(p));
if (up) { const a = actorOf(up, /(may|can|reserves? the right to|shall be entitled to)\s+(\w+\s+){0,3}?(change|amend|modify|increase|revise|vary)|(বৃদ্ধি|বাড়াতে|পরিবর্তন)/i);
  if (a && a === me) add('unilateral_change', 'You can change terms alone', 'Low', 2, 'payment', up, 'You may change prices or terms on your own. The other side may ask to cap this.', true);
  else add('unilateral_change', 'One party can change the terms', 'High', 10, 'payment', up, (a ? 'The ' + ROLE_NAME[a] : 'One party') + ' can raise the price or change terms at any time without your consent.'); }
const ri = T.match(/(increase|বৃদ্ধি)[^.।]{0,70}?(\d+(?:\.\d+)?)\s*%/i);
if (ri && +ri[2] > 10 && !risks.some(r => r.id === 'unilateral_change')) add('rent_increase', 'Steep yearly increase', 'Medium', 6, 'payment', paraAt(ri.index), 'The price rises by ' + ri[2] + '% at each step, above typical yearly increases.', me === 'landlord' || me === 'provider');
const SEV = { High: 0, Medium: 1, Low: 2 };
risks.sort((a, b) => a.favour - b.favour || SEV[a.severity] - SEV[b.severity] || b.points - a.points);
const score = Math.min(100, risks.reduce((s, r) => s + r.points, 0));
ctx.risks = risks; ctx.score = score; ctx.grade = score >= 50 ? 'High risk' : score >= 25 ? 'Medium risk' : 'Low risk';
ctx.counts = { High: risks.filter(r => !r.favour && r.severity === 'High').length, Medium: risks.filter(r => !r.favour && r.severity === 'Medium').length, Low: risks.filter(r => !r.favour && r.severity === 'Low').length,
  favour: risks.filter(r => r.favour).length, missing: risks.filter(r => r.id.startsWith('missing_')).length };
const L = ctx.language === 'Bangla' ? 'Bangla in Bengali script' : 'plain English';
const brief = risks.map(x => ({ id: x.id, title: x.title, severity: x.severity, in_your_favour: x.favour, finding: x.why, wording: x.evidence.slice(0, 280) }));
""" + gbody(
    "`You explain contract risks to a small-business owner in Bangladesh who is the ${ROLE_NAME[ctx.role]} in this ${CT_NAME[ctx.ctype]}. A rules engine already found the risks below; do not add, remove or re-rate any. The word you always means the ${ROLE_NAME[ctx.role]} (the user); each finding below already says who is affected, so keep that perspective exactly and never swap the parties. Write in ${L}, plain words, no legal jargon, no emoji.\\nOverall rule score: ${ctx.score}/100 (${ctx.grade}).\\nRisks: ${JSON.stringify(brief.length ? brief : [{ id: 'none', title: 'No rule matched' }])}.\\nReturn: explanations (one for EVERY id: {id, plain (max 2 sentences: what this means for you in practice), ask (max 1 sentence: what to ask the other side to change)}), verdict (2-3 sentences: is it reasonable to sign as it is, and the single most important thing to fix first). You are not a lawyer and this is not legal advice; never claim otherwise.`",
    schema=S({"explanations": LIST({"id": STR, "plain": STR, "ask": STR}), "verdict": STR}), temp=0.3, fast=True, max_tokens=4000)

RISK_PARSE = EMOJI_JS + r"""
if (r && r.error && !r.choices) ctx.models[ctx.models.length - 1] = 'rule-based fallback (free AI busy)';
const g = (r && r.error && !r.choices ? null : gjson(r)) || {}; const ex = arr(g.explanations);
const bn = ctx.language === 'Bangla';
const tidy = s => String(s || '').replace(EMOJI, '').replace(/\s+/g, ' ').trim();
const FB_ASK = { missing: 'Ask to add a clear clause on this point.', one_sided_termination: 'Ask for a mutual right to end the contract with the same notice for both sides.', notice_gap: 'Ask for the same notice period for both sides.',
  unlimited_liability: 'Ask to cap liability at the fees paid in the last 12 months and to exclude indirect losses.', late_fee: 'Ask for a reasonable late interest rate with an upper limit.', auto_renewal: 'Ask for renewal only by written agreement, or a short cancellation window.',
  foreign_law: 'Ask for Bangladesh law and courts or arbitration in Dhaka.', final_decision: 'Ask for disputes to go to mediation, then arbitration or a court in Dhaka.', payment_days: 'Ask for payment within 15 to 30 days and part payment in advance.',
  ip_existing: 'Ask to keep ownership of your pre-existing tools and give the client a licence to use them.', ip_before_payment: 'Ask for ownership to pass only after full payment.', non_compete: 'Ask for a short non-compete limited to direct competitors.',
  advance: 'Ask for a smaller advance, adjusted against the last months.', advance_forfeit: 'Ask for the full advance to be refundable except proven unpaid rent or damage.', unilateral_change: 'Ask that changes need written agreement from both sides.', rent_increase: 'Ask for a lower, fixed yearly increase.' };
const BN_ASK = 'অন্য পক্ষকে এই ধারাটি দুই পক্ষের জন্য সমান ও যুক্তিসংগত করার অনুরোধ করুন।';
ctx.risks = ctx.risks.map(x => { const m = ex.find(e => String(e.id || '').trim() === x.id) || {}; const fam = x.id.startsWith('missing_') ? 'missing' : x.id;
  const plain = clip(tidy(m.plain), 360), ask = clip(tidy(m.ask), 240);
  return Object.assign(x, { plain: plain || (bn ? 'এই ধারাটি আপনার জন্য ঝুঁকিপূর্ণ হতে পারে। সই করার আগে ভালো করে দেখুন।' : x.why), ask: ask || (x.favour ? '' : bn ? BN_ASK : (FB_ASK[fam] || 'Ask the other side to make this clause balanced.')), ai_text: !!plain }); });
let verdict = clip(tidy(g.verdict), 600);
if (verdict.length < 30) verdict = bn ? ('ঝুঁকি স্কোর ' + ctx.score + '/১০০। সই করার আগে লাল চিহ্নিত ধারাগুলো ঠিক করে নিন।') : ('Rule score ' + ctx.score + '/100 (' + ctx.grade + '). Fix the High items before you sign.');
ctx.verdict = verdict;
"""

REDLINE_BRIEF = CONTRACT_LIB + r"""
const tops = ctx.risks.filter(x => !x.favour).slice(0, 10);
const L = ctx.language === 'Bangla' ? 'Bangla in Bengali script' : 'plain English';
const CL = ctx.contract_bn ? 'formal Bangla in Bengali script, the same style as the contract' : 'formal contract English';
const brief = tops.map(x => ({ id: x.id, title: x.title, current_wording: x.evidence.slice(0, 380) || '(clause is missing)' }));
const facts = { key_terms: ctx.key_terms, parties: ctx.parties.map(p => p.name + (p.role ? ' (' + p.role + ')' : '')), clauses: ctx.clauses.slice(0, 24).map(c => (c.ref ? c.ref + ' ' : '') + c.title + ': ' + (c.summary || c.quote).slice(0, 200)) };
""" + gbody(
    "`You help the ${ROLE_NAME[ctx.role]} negotiate a ${CT_NAME[ctx.ctype]} in Bangladesh. For EVERY risk below suggest balanced replacement wording that a reasonable other side could accept.\\nRisks with the current wording: ${JSON.stringify(brief.length ? brief : [{ id: 'none', title: 'no risks', current_wording: '' }])}.\\nReturn: redlines (one per id: {id, suggested (the new clause text in ${CL}, max 80 words, ready to paste; for a missing clause write a short new clause), why (1 sentence in ${L})}), email {subject, body} (a polite negotiation email in ${L} from the ${ROLE_NAME[ctx.role]} to the other side: thank them, say you reviewed the draft and are keen to sign, put the exact token [[CHANGE_LIST]] on its own line where the list of requested changes goes, propose a short call this week, and sign off with the token [[SENDER]]), summary (a plain-language summary in ${L}, 120-180 words, of the contract EXACTLY AS IT IS NOW, using only these facts from the current text: ${JSON.stringify(facts)}. Describe what it is for, money and payment, how long it runs and how to end it, then name the top concerns. Never describe your suggested changes as if they were already in the contract). Never invent amounts, names or dates that are not in the contract; write [amount] or [date] instead. No emoji. This is not legal advice.`",
    schema=S({"redlines": LIST({"id": STR, "suggested": STR, "why": STR}), "email": S({"subject": STR, "body": STR}), "summary": STR}), temp=0.4, max_tokens=6000)

REDLINE_PARSE = EMOJI_JS + CONTRACT_LIB + r"""
if (r && r.error && !r.choices) ctx.models[ctx.models.length - 1] = 'rule-based fallback (free AI busy)';
const g = (r && r.error && !r.choices ? null : gjson(r)) || {}; const rl = arr(g.redlines);
const bn = ctx.language === 'Bangla', cbn = ctx.contract_bn;
const tidy = s => String(s || '').replace(EMOJI, '').replace(/[ \t]+/g, ' ').trim();
const FB = { missing_payment: 'The Client shall pay each invoice within thirty (30) days of receipt. Late amounts carry simple interest of [x]% per year.',
  missing_termination: 'Either party may terminate this Agreement by giving thirty (30) days written notice. Fees for work done up to the termination date remain payable.',
  missing_liability: 'Except for fraud or wilful misconduct, each party\'s total liability under this Agreement shall not exceed the fees paid in the twelve (12) months before the claim. Neither party is liable for indirect or consequential loss.',
  missing_confidentiality: 'Each party shall keep the other party\'s confidential information secret and use it only for this Agreement, during the term and for two (2) years after it ends.',
  missing_ip: 'On full payment, ownership of the deliverables created for the Client passes to the Client. Each party keeps its pre-existing materials.',
  missing_governing_law: 'This Agreement is governed by the laws of Bangladesh.', missing_dispute_resolution: 'The parties shall first try to settle any dispute by discussion within thirty (30) days, failing which it shall be referred to arbitration in Dhaka under the Arbitration Act 2001.',
  missing_term: 'This Agreement starts on [date] and continues for [period] unless ended earlier under its terms.', missing_deposit: 'The advance of [amount] shall be adjusted against the rent of the last month(s) or refunded within thirty (30) days of handover.',
  missing_notice: 'Either party may end this Agreement by giving the same written notice of [period].',
  one_sided_termination: 'Either party may terminate this Agreement by giving thirty (30) days written notice to the other. Fees for work done up to the termination date remain payable.',
  notice_gap: 'Either party may end this Agreement by giving the same written notice of [period] to the other party.',
  unlimited_liability: 'Except for fraud or wilful misconduct, each party\'s total liability under this Agreement shall not exceed the fees paid in the twelve (12) months before the claim. Neither party is liable for indirect or consequential loss.',
  late_fee: 'Overdue amounts carry simple interest of [x]% per year, capped at [y]% of the overdue amount.', auto_renewal: 'This Agreement may be renewed for a further term only by written agreement of both parties.',
  foreign_law: 'This Agreement is governed by the laws of Bangladesh, and the courts of Dhaka have jurisdiction.', final_decision: 'Any dispute shall first be discussed in good faith, then referred to mediation, and failing that to arbitration in Dhaka under the Arbitration Act 2001.',
  payment_days: 'The Client shall pay [x]% in advance and each invoice within fifteen (15) days of receipt.', ip_existing: 'On full payment the Client owns the deliverables made for it. The Provider keeps its pre-existing tools, code and know-how and grants the Client a non-exclusive licence to use them within the deliverables.',
  ip_before_payment: 'Ownership of the deliverables passes to the Client on receipt of full payment.', non_compete: 'For six (6) months after this Agreement ends, the Provider shall not offer the same services directly to [named competitor] without consent.',
  advance: 'The advance shall be [two] months rent, adjusted against the rent of the last months of the tenancy.', advance_forfeit: 'The advance is fully refundable within thirty (30) days of handover, less only proven unpaid rent or damage beyond normal wear and tear.',
  unilateral_change: 'Any change to the fees or terms requires written agreement of both parties.', rent_increase: 'The rent may increase by no more than [x]% every [two] years, with three (3) months written notice.' };
const BN_FB = 'এই ধারাটি এমনভাবে লিখুন যাতে দুই পক্ষের অধিকার ও দায় সমান হয় এবং কোনো পরিবর্তন উভয় পক্ষের লিখিত সম্মতিতে হয়।';
const BN_FBM = { one_sided_termination: 'যেকোনো পক্ষ অপর পক্ষকে [৩] মাসের লিখিত নোটিশ দিয়ে এই চুক্তি বাতিল করতে পারবেন।', notice_gap: 'চুক্তি শেষ করতে হলে উভয় পক্ষকে সমান [৩] মাস আগে লিখিত নোটিশ দিতে হবে।',
  final_decision: 'এই চুক্তি নিয়ে কোনো বিরোধ হলে উভয় পক্ষ প্রথমে আলোচনার মাধ্যমে মীমাংসার চেষ্টা করবেন; ব্যর্থ হলে বাংলাদেশের প্রচলিত আইন অনুযায়ী উপযুক্ত আদালতে নিষ্পত্তি হবে।',
  unilateral_change: 'ভাড়া বা কোনো শর্ত পরিবর্তন উভয় পক্ষের লিখিত সম্মতিতে হবে; ভাড়া বৃদ্ধি [২] বছরে একবার এবং সর্বোচ্চ [x]% হারে, [৩] মাস আগে লিখিত নোটিশ দিয়ে।',
  rent_increase: 'ভাড়া বৃদ্ধি [২] বছরে একবার এবং সর্বোচ্চ [x]% হারে, [৩] মাস আগে লিখিত নোটিশ দিয়ে করা যাবে।',
  advance_forfeit: 'বাসা হস্তান্তরের [৩০] দিনের মধ্যে সম্পূর্ণ অগ্রিম ফেরত দেওয়া হবে; শুধু প্রমাণিত বকেয়া ভাড়া বা স্বাভাবিক ব্যবহারের বাইরের ক্ষতির টাকা কাটা যাবে।',
  advance: 'ভাড়াটিয়া [২] মাসের ভাড়া অগ্রিম দেবেন, যা চুক্তির শেষ [২] মাসের ভাড়ার সাথে সমন্বয় করা হবে।',
  late_fee: 'নির্ধারিত তারিখের [৭] দিন পরেও ভাড়া না দিলে মাসিক ভাড়ার সর্বোচ্চ [৫]% বিলম্ব ফি প্রযোজ্য হবে।',
  unlimited_liability: 'প্রতারণা বা ইচ্ছাকৃত ক্ষতি ছাড়া কোনো পক্ষের মোট দায় গত [১২] মাসে পরিশোধিত অর্থের বেশি হবে না; পরোক্ষ ক্ষতির দায় কোনো পক্ষের থাকবে না।',
  foreign_law: 'এই চুক্তি বাংলাদেশের প্রচলিত আইন দ্বারা পরিচালিত হবে এবং ঢাকার আদালতের এখতিয়ার থাকবে।',
  missing_dispute_resolution: 'কোনো বিরোধ হলে উভয় পক্ষ প্রথমে আলোচনার মাধ্যমে মীমাংসার চেষ্টা করবেন; ব্যর্থ হলে বাংলাদেশের প্রচলিত আইন অনুযায়ী নিষ্পত্তি হবে।',
  missing_deposit: 'অগ্রিমের পরিমাণ [x] টাকা, যা শেষ মাসের ভাড়ার সাথে সমন্বয় বা হস্তান্তরের [৩০] দিনের মধ্যে ফেরত দেওয়া হবে।',
  missing_notice: 'চুক্তি শেষ করতে হলে উভয় পক্ষকে সমান [২] মাস আগে লিখিত নোটিশ দিতে হবে।', missing_term: 'এই চুক্তির মেয়াদ [তারিখ] থেকে [মেয়াদ] পর্যন্ত।' };
ctx.risks = ctx.risks.map(x => { if (x.favour) return x; const m = rl.find(e => String(e.id || '').trim() === x.id) || {};
  let s = clip(tidy(m.suggested), 700);
  const ws = t => new Set(norm(t).split(' ').filter(w => w.length > 1)); const a1 = ws(s), b1 = ws(x.evidence); let inter = 0; for (const w of a1) if (b1.has(w)) inter++;
  const same = x.evidence && a1.size && inter / Math.max(1, Math.min(a1.size, b1.size)) > 0.85;   // the model only repeated the risky clause
  const ok = s.length >= 25 && !same;
  if (!ok) s = cbn ? (BN_FBM[x.id] || BN_FB) : (FB[x.id] || 'Rewrite this clause so that both parties have the same rights, with any change only by written agreement.');
  return Object.assign(x, { suggested: s, suggest_why: clip(tidy(m.why), 260), suggested_ai: ok }); });
const asks = ctx.risks.filter(x => !x.favour).slice(0, 10);
const BN_T = { one_sided_termination: 'একতরফা চুক্তি বাতিল', notice_gap: 'অসমান নোটিশের মেয়াদ', unlimited_liability: 'সীমাহীন দায়', late_fee: 'বিলম্ব জরিমানা', auto_renewal: 'স্বয়ংক্রিয় নবায়ন', foreign_law: 'বিদেশি আইন বা আদালত',
  final_decision: 'এক পক্ষের সিদ্ধান্তই চূড়ান্ত', payment_days: 'দেরিতে পেমেন্ট', ip_existing: 'আগের টুল ও কোডের মালিকানা', ip_before_payment: 'পেমেন্টের আগেই মালিকানা হস্তান্তর', non_compete: 'দীর্ঘ নন-কম্পিট', advance: 'বেশি অগ্রিম', advance_forfeit: 'অগ্রিম ফেরত না দেওয়া',
  unilateral_change: 'এক পক্ষের ইচ্ছামতো শর্ত বা ভাড়া বদল', rent_increase: 'বেশি হারে মূল্যবৃদ্ধি' };
const ttl = x => bn ? (BN_T[x.id] || (x.id.startsWith('missing_') ? 'অনুপস্থিত ধারা: ' + NAMES[x.type] : x.title)) : x.title;
const list = asks.map((x, i) => (bn ? BND(i + 1) : (i + 1)) + '. ' + ttl(x) + (x.ref ? ' (' + (bn ? 'ধারা ' : 'clause ') + x.ref + ')' : '') + ': ' + x.ask).join('\n');
const sender = ctx.company || (bn ? '[আপনার নাম]' : '[Your name]');
const e = g.email || {};
let body = tidy(String(e.body || '').replace(/\r/g, '')).replace(/\n{3,}/g, '\n\n');
if (body.length < 60) body = bn ? 'প্রিয় মহোদয়,\n\nচুক্তির খসড়াটি পাঠানোর জন্য ধন্যবাদ। আমরা পড়ে দেখেছি এবং সই করতে আগ্রহী। তবে নিচের বিষয়গুলো পরিবর্তনের অনুরোধ করছি:\n\n[[CHANGE_LIST]]\n\nএ সপ্তাহে একটি ছোট কলে আলোচনা করা যায় কি?\n\nধন্যবাদান্তে,\n[[SENDER]]'
  : 'Dear Sir or Madam,\n\nThank you for sharing the draft agreement. We have reviewed it and are keen to sign. Before we do, we would like to request the following changes:\n\n[[CHANGE_LIST]]\n\nCould we have a short call this week to agree on these points?\n\nBest regards,\n[[SENDER]]';
if (!body.includes('[[CHANGE_LIST]]')) body = body.replace(/\n\n/, '\n\n[[CHANGE_LIST]]\n\n');
if (!body.includes('[[CHANGE_LIST]]')) body += '\n\n[[CHANGE_LIST]]';
if (!body.includes('[[SENDER]]')) body += '\n\n[[SENDER]]';
body = body.replace(/\[\[CHANGE_LIST\]\]/g, list || (bn ? '(কোনো বড় পরিবর্তন দরকার নেই)' : '(no major changes needed)')).replace(/\[\[SENDER\]\]/g, sender).replace(/\[\[[A-Z_]+\]\]/g, '');
const subject = clip(tidy(e.subject).replace(/\[\[[A-Z_]+\]\]/g, ''), 140) || (bn ? 'চুক্তির খসড়া নিয়ে কয়েকটি পরিবর্তনের অনুরোধ' : 'Requested changes to the draft agreement');
let summary = clip(tidy(g.summary), 1600);
if (summary.length < 80) { const kt0 = ctx.key_terms || {}; const CTB = { service: 'সেবা চুক্তি', rental: 'বাড়ি ভাড়ার চুক্তি', nda: 'গোপনীয়তা চুক্তি', supply: 'সরবরাহ চুক্তি', employment: 'চাকরি বা পরামর্শ চুক্তি', other: 'চুক্তি' };
  const facts = bn ? [kt0.price_or_rent && ('মূল্য বা ভাড়া: ' + kt0.price_or_rent), kt0.duration && ('মেয়াদ: ' + kt0.duration), kt0.payment_due && ('পরিশোধ: ' + kt0.payment_due), kt0.notice_period && ('নোটিশ: ' + kt0.notice_period)]
    : [kt0.price_or_rent && ('Price or rent: ' + kt0.price_or_rent), kt0.duration && ('Duration: ' + kt0.duration), kt0.payment_due && ('Payment: ' + kt0.payment_due), kt0.notice_period && ('Notice: ' + kt0.notice_period)];
  const cl = ctx.clauses.filter(c => c.summary).slice(0, 6).map(c => c.summary);
  summary = (bn ? ('এটি একটি ' + CTB[ctx.ctype] + ', ঝুঁকি স্কোর ' + BND(ctx.score) + '/১০০ (' + (ctx.score >= 50 ? 'উচ্চ' : ctx.score >= 25 ? 'মাঝারি' : 'কম') + ' ঝুঁকি)। ') : ('This is a ' + CT_NAME[ctx.ctype] + ' with a rule score of ' + ctx.score + '/100 (' + ctx.grade + '). '))
    + facts.filter(Boolean).join('. ') + (facts.some(Boolean) ? (bn ? '। ' : '. ') : '') + cl.join(' ') + (cl.length ? ' ' : '')
    + (bn ? 'প্রধান উদ্বেগ: ' : 'Main concerns: ') + asks.slice(0, 4).map(ttl).join(bn ? '; ' : '; ') + (bn ? '।' : '.'); }
const kt = ctx.key_terms || {};
const row = (k, v) => v ? [k, v] : null;
ctx.key_rows = [row('Parties', ctx.parties.map(p => p.name + (p.role ? ' (' + p.role + ')' : '')).join(' · ')), row('Start', kt.start_date), row('Duration', kt.duration), row('Price / rent', kt.price_or_rent), row('Payment due', kt.payment_due),
  row('Notice period', kt.notice_period), row('Governing law', kt.governing_law), row('Disputes', kt.disputes)].filter(Boolean);
ctx.email = { subject, body }; ctx.summary = summary;
"""


def contract():
    lib = CONTRACT_LIB
    ai_sub("szCsCntrExtr0001", "CS-C · Contract · 1 Clause extraction (AI) + quote check in code",
           "## Sub-workflow 1 · Clause extraction\nThe free LLM splits the contract (English or Bangla) into clauses, classifies each one (payment, termination, liability, IP, confidentiality, governing law, auto-renewal...) and copies a short exact quote.\n\n**Code then** checks every quote against the contract text, drops duplicates and unknown types, and works out which essential clauses are present. If the AI answer cannot be verified, a code splitter on numbered clauses takes over, so the next steps always run on the real text.",
           EXTRACT_BRIEF, EXTRACT_PARSE, note_h=290)
    ai_sub("szCsCntrRisk0002", "CS-C · Contract · 2 Risk rules engine (code) + plain-word explanations (AI)",
           "## Sub-workflow 2 · Risk score\n**Rules in code**, each with points and the exact wording as evidence: missing essential clauses, one-sided termination, unequal notice, unlimited liability, late-fee rate turned into a yearly %, automatic renewal, foreign law or courts, one party deciding disputes, long payment terms, IP that takes your existing tools, long non-compete, large or forfeitable advance, one party changing the price.\n\nThe free LLM only explains each risk in plain English or Bangla and says what to ask for. It cannot add or re-rate risks.",
           RISK_BRIEF, RISK_PARSE, note_h=320)
    ai_sub("szCsCntrRedl0003", "CS-C · Contract · 3 Redlines, negotiation email, summary (AI)",
           "## Sub-workflow 3 · Redlines\nFor every flagged clause the free LLM drafts safer, balanced wording, plus a negotiation email and a one-page plain-language summary.\n\nGuard: code keeps only redlines for real risk ids, falls back to tested template wording when the model fails, inserts the numbered change list into the email itself and builds the key-terms table from verified quotes. Not legal advice.",
           REDLINE_BRIEF, REDLINE_PARSE, note_h=270)

    wf = WF("CASE C · AI Contract Review & Risk Flagger (public demo · main)", "szCsCntrMain0001")
    arch_note(wf, "## AI Contract Review & Risk Flagger\nEntry points: custom web UI `GET /webhook/contract-review`, its JSON API `POST /webhook/contract-review-api`, and the public n8n form `/form/demo-contract-review` (separate form-entry workflow).\n\nStart (validate, mask phone, email, NID and bank numbers, rate limit) → **SW1** AI clause extraction + quote check (code) → **SW2** risk rules engine (code) + plain explanations (AI) → **SW3** redlines, negotiation email, summary (AI with code guards) → report.\n\nIn production: contracts arrive by email or Google Drive, the report goes to the owner on WhatsApp or Slack, and a lawyer reviews High items. Not legal advice · fictional data · free models.", h=360)
    calls = [("SW1 · Clause extraction", "szCsCntrExtr0001"), ("SW2 · Risk rules + explanations", "szCsCntrRisk0002"), ("SW3 · Redlines + email", "szCsCntrRedl0003")]
    multi_main(wf, "contract-review", "contract-review-api", ui_e.contract_html(N8N_URL + "/webhook/contract-review-api", GH + REPO_CONTRACT), CONTRACT_START, calls, r"""
const SC = { High: '#d93a3f', Medium: '#c27c0e', Low: '#7b8798' };
const result = { ctype: ctx.ctype, role: ctx.role, language: ctx.language, contract_bn: ctx.contract_bn, masked: ctx.masked, score: ctx.score, grade: ctx.grade, counts: ctx.counts, verdict: ctx.verdict,
  risks: ctx.risks, clauses: ctx.clauses.map(c => ({ ref: c.ref, title: c.title, type: c.type, quote: c.quote, summary: c.summary, verified: c.verified })), present: ctx.present, extract_source: ctx.extract_source, verified_pct: ctx.verified_pct,
  key_rows: ctx.key_rows, email: ctx.email, summary: ctx.summary, engine, seconds };
const gc = ctx.score >= 50 ? '#d93a3f' : ctx.score >= 25 ? '#c27c0e' : '#1f9d55';
const html = '<div style="text-align:center">' + BADGE('Risk score ' + ctx.score + '/100 · ' + ctx.grade, gc) + ' ' + BADGE(ctx.counts.High + ' high', '#d93a3f') + ' ' + BADGE(ctx.counts.missing + ' missing clauses', '#5e5ce6') + '</div>' +
  '<div ' + CARD + '><b>Verdict</b>' + P(esc(ctx.verdict)) + P('<small>Not legal advice. A rules engine and a free AI model flag common risks; ask a lawyer before signing anything important.</small>') + '</div>' +
  '<div ' + CARD + '><b>Risks found</b>' + GRID(['Risk', 'Severity', 'What it means', 'Ask for'], ctx.risks.map(x => ['<b>' + esc(x.title) + '</b>' + (x.ref ? '<br><small>clause ' + esc(x.ref) + '</small>' : ''), '<b style="color:' + (x.favour ? '#1f9d55' : SC[x.severity]) + '">' + (x.favour ? 'In your favour' : esc(x.severity)) + '</b>', esc(x.plain), esc(x.ask)])) + '</div>' +
  ctx.risks.filter(x => !x.favour && x.suggested).map(x => '<div ' + CARD + '><b>Redline · ' + esc(x.title) + '</b>' + (x.evidence ? H('Current wording') + P('<i>' + esc(x.evidence) + '</i>') : '') + H('Safer wording') + P(esc(x.suggested)) + '</div>').join('') +
  '<div ' + CARD + '><b>Negotiation email</b>' + P(nl2br('Subject: ' + ctx.email.subject + '\n\n' + ctx.email.body)) + '</div>' +
  '<div ' + CARD + '><b>One-page summary</b>' + P(nl2br(ctx.summary)) + (ctx.key_rows.length ? TABLE(ctx.key_rows) : '') + '</div>' +
  P('<small>Clause table, risk gauge and report download: <a href="https://n8n.saizul.com/webhook/contract-review">open the custom review page</a>.</small>') + FOOT;""")
    wf.dump()
    form_entry("szCsCntrForm0001", "CS-C · Contract · Form entry (public n8n form)", "szCsCntrMain0001", "AI Contract Review & Risk Flagger · live demo",
               "Paste a contract in English or Bangla (fictional parties only; phone, email, NID and bank numbers are masked before any AI call). Five connected n8n workflows split it into clauses, score the risks with a rules engine, explain them in plain words and draft safer wording plus a negotiation email. A sample service agreement is pre-filled. Not legal advice.\n\nRisk gauge, clause table and report download in the custom UI: " + N8N_URL + "/webhook/contract-review",
               "demo-contract-review", [
                   field("Your side in this contract", "role", "dropdown", required=True, options=["Service provider / vendor", "Client / buyer", "Tenant", "Landlord", "Not sure"]),
                   field("Contract type", "ctype", "dropdown", options=["Detect automatically", "Service agreement", "Rental / lease deed", "NDA", "Supply / sales agreement", "Employment / consultancy", "Other"]),
                   field("Explain in", "language", "dropdown", options=["English", "Bangla"]),
                   field("Your name or company (fictional, optional)", "company", placeholder="Nilkhet Digital Solutions Ltd."),
                   field("Contract text", "contract", "textarea", required=True, extra={"defaultValue": ui_e.SAMPLE_CONTRACT}),
               ], "Review contract", "Contract review ready")
    return wf.id


# ============================================================================================
# E2 · AI Dues Collection & Payment Reminder Agent
# ============================================================================================
DUES_LIB = r"""
const HOL = __HOL__, DAY = 864e5;
const iso = t => new Date(t).toISOString().slice(0, 10);
const wd = t => new Date(t).getUTCDay();
const WDN = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
const MN = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const nice = s => { const d = new Date(s + 'T00:00:00Z'); return d.getUTCDate() + ' ' + MN[d.getUTCMonth()] + ' ' + d.getUTCFullYear(); };
const tk = v => Math.round(v).toLocaleString('en-IN');
const BND = s => String(s).replace(/\d/g, d => '০১২৩৪৫৬৭৮৯'[d]);
const BMN = ['জানুয়ারি', 'ফেব্রুয়ারি', 'মার্চ', 'এপ্রিল', 'মে', 'জুন', 'জুলাই', 'আগস্ট', 'সেপ্টেম্বর', 'অক্টোবর', 'নভেম্বর', 'ডিসেম্বর'];
const niceBn = s => { const d = new Date(s + 'T00:00:00Z'); return BND(d.getUTCDate()) + ' ' + BMN[d.getUTCMonth()] + ' ' + BND(d.getUTCFullYear()); };
"""

DUES_START = r"""
const raw = String(pick(f, 'csv', 'Customer ledger (CSV)') || '').trim().slice(0, 150000);
if (raw.split(/\r?\n/).filter(l => l.trim()).length < 3) throw new Error('Please paste the customer ledger CSV (a header row and at least 2 invoices) or press Load sample.');
function parseCsv(t){ const rows = []; let row = [], cell = '', q = false;
  for (let i = 0; i < t.length; i++) { const c = t[i];
    if (q) { if (c === '"') { if (t[i + 1] === '"') { cell += '"'; i++; } else q = false; } else cell += c; }
    else if (c === '"') q = true; else if (c === ',' || c === ';' || c === '\t') { row.push(cell); cell = ''; }
    else if (c === '\n' || c === '\r') { if (c === '\r' && t[i + 1] === '\n') i++; row.push(cell); rows.push(row); row = []; cell = ''; } else cell += c; }
  row.push(cell); rows.push(row); return rows.map(r => r.map(x => x.trim())).filter(r => r.some(x => x)); }
const rows = parseCsv(raw.replace(/[০-৯]/g, d => '০১২৩৪৫৬৭৮৯'.indexOf(d)));
const head = rows[0].map(h => h.toLowerCase().replace(/[^a-z0-9]+/g, '_').replace(/^_+|_+$/g, ''));
const col = (...n) => { for (const x of n) { const i = head.indexOf(x); if (i >= 0) return i; } return -1; };
const C = { cid: col('customer_id', 'customer_code', 'code', 'id'), name: col('customer', 'customer_name', 'name', 'shop', 'party'), area: col('area', 'location', 'zone', 'thana'), phone: col('phone', 'mobile', 'contact'),
  inv: col('invoice_no', 'invoice', 'inv_no', 'bill_no', 'memo', 'memo_no'), idate: col('invoice_date', 'bill_date', 'date'), due: col('due_date', 'due'), amount: col('amount', 'invoice_amount', 'bill_amount', 'total'),
  paid: col('paid', 'paid_amount', 'received'), lpd: col('last_payment_date', 'last_paid', 'last_payment'), pdate: col('promised_date', 'promise_date', 'promise'), pamt: col('promised_amount', 'promise_amount'),
  ch: col('channel', 'payment_channel', 'method', 'payment_method'), terms: col('credit_days', 'terms') };
if (C.cid < 0 && C.name < 0) throw new Error('The CSV needs a "customer_id" or "customer" column.');
if (C.amount < 0) throw new Error('The CSV needs an "amount" column (invoice amount in BDT).');
if (C.due < 0 && C.idate < 0) throw new Error('The CSV needs a "due_date" or "invoice_date" column.');
const pd = s => { s = String(s || '').trim(); let m; if ((m = s.match(/^(\d{4})-(\d{1,2})-(\d{1,2})$/))) return Date.UTC(+m[1], +m[2] - 1, +m[3]);
  if ((m = s.match(/^(\d{1,2})[\/.-](\d{1,2})[\/.-](\d{2,4})$/))) return Date.UTC(+m[3] < 100 ? 2000 + +m[3] : +m[3], +m[2] - 1, +m[1]); return NaN; };
const num = v => { const x = Number(String(v ?? '').replace(/[, ৳]|tk|bdt/gi, '')); return isFinite(x) && x > 0 ? x : 0; };
const todayT = Date.parse(new Date(Date.now() + 6 * 3600e3).toISOString().slice(0, 10) + 'T00:00:00Z');
const asIn = pd(pick(f, 'as_of', 'As-of date (YYYY-MM-DD, empty = today)'));
let asOf = isFinite(asIn) && Math.abs(asIn - todayT) < 800 * 864e5 ? asIn : todayT;
const SAMPLE_REF = Date.parse('__SAMPLE_REF__T00:00:00Z');
const ids = rows.slice(1).map(r => C.cid >= 0 ? r[C.cid] : '');
const shift = !isFinite(asIn) && ids.length && ids.every(x => /^SMP-/.test(x)) ? asOf - SAMPLE_REF : 0;   // sample ledger re-based to today
const D = s => { const t = pd(s); return isFinite(t) ? new Date(t + shift).toISOString().slice(0, 10) : ''; };
const inv = [];
for (const r of rows.slice(1, 401)) {
  const name = clip(String(C.name >= 0 ? r[C.name] : r[C.cid]).trim(), 60), cid = clip(String(C.cid >= 0 ? r[C.cid] : name).trim(), 30);
  const amount = num(r[C.amount]); if (!name || !amount) continue;
  let due = C.due >= 0 ? D(r[C.due]) : ''; const idate = C.idate >= 0 ? D(r[C.idate]) : '';
  if (!due && idate) due = new Date(Date.parse(idate + 'T00:00:00Z') + (C.terms >= 0 ? Math.min(180, num(r[C.terms])) || 30 : 30) * 864e5).toISOString().slice(0, 10);
  if (!due) continue;
  inv.push({ cid, name, area: clip(C.area >= 0 ? r[C.area] : '', 40) || 'Other', phone: clip(C.phone >= 0 ? r[C.phone] : '', 20), inv: clip(C.inv >= 0 ? r[C.inv] : '', 30) || ('INV-' + (inv.length + 1)),
    idate, due, amount: Math.round(amount), paid: Math.round(Math.min(amount, C.paid >= 0 ? num(r[C.paid]) : 0)), lpd: C.lpd >= 0 ? D(r[C.lpd]) : '', pdate: C.pdate >= 0 ? D(r[C.pdate]) : '',
    pamt: Math.round(C.pamt >= 0 ? num(r[C.pamt]) : 0), channel: clip(C.ch >= 0 ? r[C.ch] : '', 20) || 'bKash' });
}
if (inv.length < 2) throw new Error('Please include at least 2 invoices with an amount and a due date (YYYY-MM-DD or DD/MM/YYYY).');
if (new Set(inv.map(x => x.cid)).size > 80) throw new Error('This free demo handles up to 80 customers at a time.');
const language = /bang|বাংলা/i.test(pick(f, 'language', 'Reminders in')) ? 'Bangla' : 'English';
const business = clip(String(pick(f, 'business', 'Your business name (fictional)') || '').replace(/[<>]/g, '').trim() || 'Demo Traders', 60);
const slug = business.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'shop';
return [{ json: { ctx: { ok: true, via, t0, as_of: iso(asOf), shifted: shift !== 0, business, language, invoices: inv, pay_base: 'https://pay.example.com/' + slug + '/', truncated: rows.length - 1 > 400, models: [] } } }];
""".replace("iso(asOf)", "new Date(asOf).toISOString().slice(0, 10)")

AGEING_JS = r"""
const A = Date.parse(ctx.as_of + 'T00:00:00Z'), T = s => s ? Date.parse(s + 'T00:00:00Z') : NaN;
const BK = ['Not due', '1-30', '31-60', '61-90', '90+'];
const bucket = d => d <= 0 ? 'Not due' : d <= 30 ? '1-30' : d <= 60 ? '31-60' : d <= 90 ? '61-90' : '90+';
const by = {};
for (const x of ctx.invoices) { const out = x.amount - x.paid; if (out <= 0) continue; const days = Math.round((A - T(x.due)) / DAY);
  const c = by[x.cid] = by[x.cid] || { cid: x.cid, name: x.name, area: x.area, phone: x.phone, channel: x.channel, invoices: [], last_payment: '', promise: null };
  c.invoices.push({ inv: x.inv, idate: x.idate, due: x.due, amount: x.amount, paid: x.paid, out, days, bucket: bucket(days) });
  if (x.lpd && x.lpd > c.last_payment) c.last_payment = x.lpd;
  if (x.pdate && (!c.promise || x.pdate > c.promise.date)) c.promise = { date: x.pdate, amount: x.pamt }; }
for (const x of ctx.invoices) { const c = by[x.cid]; if (c && x.lpd && x.lpd > c.last_payment) c.last_payment = x.lpd; }
const customers = Object.values(by).map(c => {
  c.invoices.sort((a, b) => a.due < b.due ? -1 : 1);
  c.total = c.invoices.reduce((s, i) => s + i.out, 0);
  c.overdue = c.invoices.filter(i => i.days > 0).reduce((s, i) => s + i.out, 0);
  c.buckets = Object.fromEntries(BK.map(b => [b, c.invoices.filter(i => i.bucket === b).reduce((s, i) => s + i.out, 0)]));
  c.oldest = Math.max(...c.invoices.map(i => i.days));
  c.next_due = c.invoices.filter(i => i.days <= 0).map(i => i.due).sort()[0] || '';
  let ps = '';
  if (c.promise) { const pt = T(c.promise.date); if (pt < A) ps = c.last_payment && c.last_payment >= c.promise.date ? 'Kept' : 'Broken'; else ps = pt === A ? 'Due today' : 'Upcoming'; c.promise.status = ps; c.promise.days_away = Math.round((pt - A) / DAY); }
  const since = c.last_payment ? Math.round((A - T(c.last_payment)) / DAY) : null;
  const f90 = c.total ? c.buckets['90+'] / c.total : 0;
  const why = [];
  let risk = Math.min(45, Math.max(0, c.oldest) / 2); if (c.oldest > 0) why.push('oldest invoice ' + c.oldest + ' days overdue (+' + Math.round(Math.min(45, c.oldest / 2)) + ')');
  if (f90 > 0) { risk += 20 * f90; why.push(Math.round(f90 * 100) + '% of the balance is over 90 days (+' + Math.round(20 * f90) + ')'); }
  if (ps === 'Broken') { risk += 18; why.push('broke a payment promise (+18)'); }
  if (since === null) { if (c.oldest > 30) { risk += 8; why.push('no payment on record (+8)'); } }
  else if (since > 60) { risk += 10; why.push('no payment for ' + since + ' days (+10)'); } else if (since > 30) { risk += 5; why.push('no payment for ' + since + ' days (+5)'); }
  if (c.total > 100000) { risk += 7; why.push('balance above BDT 1 lakh (+7)'); } else if (c.total > 50000) { risk += 4; why.push('balance above BDT 50,000 (+4)'); }
  if (ps === 'Upcoming' || ps === 'Due today') { risk -= 8; why.push('has a payment promise coming up (-8)'); }
  risk = Math.max(0, Math.min(100, Math.round(risk)));
  const level = risk >= 60 ? 'High' : risk >= 35 ? 'Medium' : 'Low';
  let stage;
  if (ps === 'Broken' && c.overdue > 0) stage = 'Broken promise';
  else if ((ps === 'Upcoming' && c.promise.days_away <= 7) || ps === 'Due today') stage = 'Promise follow-up';
  else if (c.oldest <= 0) stage = c.next_due && (T(c.next_due) - A) / DAY <= 7 ? 'Due soon' : 'Not due';
  else stage = c.oldest <= 30 ? 'Friendly' : c.oldest <= 60 ? 'Reminder' : c.oldest <= 90 ? 'Firm' : 'Final notice';
  const priority = Math.round(risk * Math.log10(c.total + 10) * 10) / 10;
  return Object.assign(c, { since_payment: since, risk, level, risk_why: why, stage, priority });
}).sort((a, b) => b.priority - a.priority);
if (!customers.length) throw new Error('Every invoice in this ledger is fully paid. Nothing to collect.');
const sum = f => customers.reduce((s, c) => s + f(c), 0);
ctx.customers = customers;
ctx.ageing = { buckets: BK.map(b => ({ bucket: b, amount: sum(c => c.buckets[b]), customers: customers.filter(c => c.buckets[b] > 0).length })), total: sum(c => c.total), overdue: sum(c => c.overdue),
  over90: sum(c => c.buckets['90+']), customers: customers.length, overdue_customers: customers.filter(c => c.overdue > 0).length, broken: customers.filter(c => c.stage === 'Broken promise').length,
  promises: customers.filter(c => c.stage === 'Promise follow-up').length, high: customers.filter(c => c.level === 'High').length, invoices: customers.reduce((s, c) => s + c.invoices.length, 0) };
ctx.ageing.overdue_pct = ctx.ageing.total ? Math.round(100 * ctx.ageing.overdue / ctx.ageing.total) : 0;
"""

STAGES = ["Due soon", "Friendly", "Reminder", "Firm", "Final notice", "Promise follow-up", "Broken promise"]

MSG_BRIEF = r"""
const ORDER = __STAGES__;
const act = ctx.customers.filter(c => c.stage !== 'Not due');
const stages = ORDER.filter(s => act.some(c => c.stage === s));
const L = ctx.language === 'Bangla' ? 'Bangla in Bengali script (polite, simple business Bangla as used by Dhaka wholesalers)' : 'clear, polite business English';
const anon = act.slice(0, 10).map((c, i) => ({ ref: 'C' + (i + 1), stage: c.stage, invoices: c.invoices.length, partly_paid: c.invoices.some(x => x.paid > 0), broke_promise: c.promise && c.promise.status === 'Broken', promise_coming: c.promise && /Upcoming|Due today/.test(c.promise.status), risk: c.level }));
""" + gbody(
    "`You write payment reminder templates for ${ctx.business}, a fictional wholesale business in Dhaka, Bangladesh, to its trade customers (shops). Write in ${L}.\\nTone by stage: Due soon = friendly heads-up before the due date; Friendly = warm, assume it was simply missed; Reminder = polite but clear; Firm = firm, ask for a payment date today and say new credit may be paused; Final notice = formal final notice before supply on credit is stopped and the account goes to our recovery team, still respectful; Promise follow-up = thank them for their promise and confirm it; Broken promise = disappointed but respectful, ask for a new firm date and a part payment now.\\nStages needed: ${JSON.stringify(stages.length ? stages : ['Friendly'])}.\\nUse ONLY these tokens for facts, exactly as written: [[NAME]] (customer), [[AMOUNT]] (total due), [[INVOICES]] (invoice list), [[DAYS]] (days overdue), [[DUE_DATE]], [[PROMISE_DATE]], [[PAY_LINK]], [[BUSINESS]]. Never write any number, amount, date, phone number or bank detail yourself. No emoji. Never threaten, insult or shame, and no legal threats.\\nReturn: templates (one for EVERY stage: {stage, whatsapp (max 60 words, starts with a greeting and [[NAME]], includes [[AMOUNT]] and [[PAY_LINK]]), email_subject, email_body (60-120 words, greeting with [[NAME]], must include [[AMOUNT]], [[INVOICES]] and [[PAY_LINK]], sign off with [[BUSINESS]] accounts team)}), notes (one for EVERY ref: {ref, line (one short sentence in ${L} for the collector's phone call script about this customer's situation, no numbers)}).\\nCustomers (anonymous): ${JSON.stringify(anon)}`",
    schema=S({"templates": LIST({"stage": STR, "whatsapp": STR, "email_subject": STR, "email_body": STR}), "notes": LIST({"ref": STR, "line": STR})}), temp=0.5, max_tokens=6000)

MSG_PARSE = EMOJI_JS + MONEY_STRIP + r"""
if (r && r.error && !r.choices) ctx.models[ctx.models.length - 1] = 'rule-based fallback (free AI busy)';
const g = (r && r.error && !r.choices ? null : gjson(r)) || {};
const bn = ctx.language === 'Bangla';
const TOK = /\[\[[A-Z_]+\]\]/g;
// guard: drop any sentence where the AI wrote a digit itself (amounts and dates only come from code tokens)
const clean = s => String(s || '').replace(EMOJI, '').replace(/\r/g, '').split(/\n/).map(line => line.split(/(?<=[.!?।])\s+/).filter(x => !/[0-9০-৯]/.test(x.replace(TOK, ''))).join(' ')).join('\n').replace(/\n{3,}/g, '\n\n').trim();
const FB_EN = { 'Due soon': ['Hello [[NAME]], a friendly reminder from [[BUSINESS]]: [[AMOUNT]] falls due on [[DUE_DATE]]. You can pay here: [[PAY_LINK]]. Thank you for your business.', 'Payment due soon',
    'Dear [[NAME]],\n\nThis is a friendly reminder that [[AMOUNT]] for the invoices below falls due on [[DUE_DATE]].\n\n[[INVOICES]]\n\nYou can pay by bKash, Nagad or bank transfer here: [[PAY_LINK]]\n\nThank you,\n[[BUSINESS]] accounts team'],
  'Friendly': ['Hello [[NAME]], hope all is well. Our records show [[AMOUNT]] is still open with [[BUSINESS]]. If already paid, please ignore. Pay here: [[PAY_LINK]]', 'A quick reminder about your open invoices',
    'Dear [[NAME]],\n\nWe hope business is going well. Our records show the invoices below are still open, total [[AMOUNT]]:\n\n[[INVOICES]]\n\nIt may simply have been missed. You can pay here: [[PAY_LINK]]\n\nIf you have already paid, please ignore this message.\n\nThank you,\n[[BUSINESS]] accounts team'],
  'Reminder': ['Dear [[NAME]], [[AMOUNT]] has been overdue for [[DAYS]] days. Please arrange payment this week: [[PAY_LINK]]. Thank you. [[BUSINESS]]', 'Reminder: overdue invoices',
    'Dear [[NAME]],\n\nThe invoices below are now [[DAYS]] days overdue, total [[AMOUNT]]:\n\n[[INVOICES]]\n\nPlease arrange payment this week here: [[PAY_LINK]], or reply with the date you can pay.\n\nThank you,\n[[BUSINESS]] accounts team'],
  'Firm': ['Dear [[NAME]], [[AMOUNT]] is [[DAYS]] days overdue. Please pay or confirm a payment date today, otherwise new credit orders may be paused. [[PAY_LINK]]', 'Overdue account: please confirm a payment date today',
    'Dear [[NAME]],\n\nYour account has [[AMOUNT]] overdue by [[DAYS]] days:\n\n[[INVOICES]]\n\nPlease pay or confirm a firm payment date today. Until then, new orders on credit may be paused.\n\nPay here: [[PAY_LINK]]\n\n[[BUSINESS]] accounts team'],
  'Final notice': ['Dear [[NAME]], final notice: [[AMOUNT]] is [[DAYS]] days overdue. Please pay now to avoid credit being stopped and the account going to our recovery team. [[PAY_LINK]]', 'Final notice: overdue balance',
    'Dear [[NAME]],\n\nThis is a final notice. The invoices below are [[DAYS]] days overdue, total [[AMOUNT]]:\n\n[[INVOICES]]\n\nPlease pay now here: [[PAY_LINK]]. If we do not hear from you, supply on credit will stop and the account will be handed to our recovery team.\n\n[[BUSINESS]] accounts team'],
  'Promise follow-up': ['Hello [[NAME]], thank you for your promise to pay [[AMOUNT]] on [[PROMISE_DATE]]. Here is the link for your convenience: [[PAY_LINK]]. [[BUSINESS]]', 'Thank you for your payment commitment',
    'Dear [[NAME]],\n\nThank you for confirming that you will pay on [[PROMISE_DATE]]. For your reference, the open invoices are:\n\n[[INVOICES]]\n\nTotal: [[AMOUNT]]. Pay here: [[PAY_LINK]]\n\nThank you,\n[[BUSINESS]] accounts team'],
  'Broken promise': ['Dear [[NAME]], we did not receive the payment promised for [[PROMISE_DATE]]. [[AMOUNT]] is still due. Please make a part payment today and share a new date: [[PAY_LINK]]', 'Missed payment promise',
    'Dear [[NAME]],\n\nWe were expecting your payment on [[PROMISE_DATE]] but have not received it. The balance of [[AMOUNT]] is still open:\n\n[[INVOICES]]\n\nPlease make a part payment today and let us know a new firm date. Pay here: [[PAY_LINK]]\n\n[[BUSINESS]] accounts team'] };
const FB_BN = { 'Due soon': ['আসসালামু আলাইকুম [[NAME]], [[BUSINESS]] থেকে মনে করিয়ে দিচ্ছি: [[DUE_DATE]] তারিখে [[AMOUNT]] পরিশোধের সময়। লিংক: [[PAY_LINK]]। ধন্যবাদ।', 'পরিশোধের তারিখ কাছে',
    'প্রিয় [[NAME]],\n\nনিচের ইনভয়েসগুলোর [[AMOUNT]] পরিশোধের তারিখ [[DUE_DATE]]।\n\n[[INVOICES]]\n\nবিকাশ, নগদ বা ব্যাংকে পরিশোধ করতে পারেন: [[PAY_LINK]]\n\nধন্যবাদ,\n[[BUSINESS]] হিসাব বিভাগ'],
  'Friendly': ['আসসালামু আলাইকুম [[NAME]], আশা করি ভালো আছেন। [[BUSINESS]]-এ আপনার [[AMOUNT]] বকেয়া রয়েছে। পরিশোধ করে থাকলে এই বার্তাটি উপেক্ষা করুন। লিংক: [[PAY_LINK]]', 'বকেয়া ইনভয়েসের কথা মনে করিয়ে দিচ্ছি',
    'প্রিয় [[NAME]],\n\nআশা করি ব্যবসা ভালো চলছে। আমাদের হিসাবে নিচের ইনভয়েসগুলো এখনো বকেয়া, মোট [[AMOUNT]]:\n\n[[INVOICES]]\n\nহয়তো খেয়াল করা হয়নি। পরিশোধের লিংক: [[PAY_LINK]]\n\nধন্যবাদ,\n[[BUSINESS]] হিসাব বিভাগ'],
  'Reminder': ['প্রিয় [[NAME]], [[AMOUNT]] [[DAYS]] দিন ধরে বকেয়া। এই সপ্তাহের মধ্যে পরিশোধের অনুরোধ রইল: [[PAY_LINK]]। ধন্যবাদ, [[BUSINESS]]', 'বকেয়া পরিশোধের অনুরোধ',
    'প্রিয় [[NAME]],\n\nনিচের ইনভয়েসগুলো [[DAYS]] দিন ধরে বকেয়া, মোট [[AMOUNT]]:\n\n[[INVOICES]]\n\nএই সপ্তাহের মধ্যে পরিশোধ করুন অথবা কবে দিতে পারবেন জানান। লিংক: [[PAY_LINK]]\n\nধন্যবাদ,\n[[BUSINESS]] হিসাব বিভাগ'],
  'Firm': ['প্রিয় [[NAME]], [[AMOUNT]] [[DAYS]] দিন ধরে বকেয়া। আজই পরিশোধ করুন বা নির্দিষ্ট তারিখ জানান, না হলে নতুন বাকিতে মাল দেওয়া বন্ধ থাকতে পারে। [[PAY_LINK]]', 'আজই পরিশোধের তারিখ জানান',
    'প্রিয় [[NAME]],\n\nআপনার হিসাবে [[AMOUNT]] [[DAYS]] দিন ধরে বকেয়া:\n\n[[INVOICES]]\n\nআজই পরিশোধ করুন অথবা নির্দিষ্ট তারিখ জানান। ততদিন বাকিতে নতুন অর্ডার বন্ধ থাকতে পারে।\n\nলিংক: [[PAY_LINK]]\n\n[[BUSINESS]] হিসাব বিভাগ'],
  'Final notice': ['প্রিয় [[NAME]], চূড়ান্ত নোটিশ: [[AMOUNT]] [[DAYS]] দিন ধরে বকেয়া। এখনই পরিশোধ করুন, না হলে বাকি বন্ধ হবে এবং হিসাবটি আদায় টিমের কাছে যাবে। [[PAY_LINK]]', 'চূড়ান্ত নোটিশ: বকেয়া পরিশোধ',
    'প্রিয় [[NAME]],\n\nএটি চূড়ান্ত নোটিশ। নিচের ইনভয়েসগুলো [[DAYS]] দিন ধরে বকেয়া, মোট [[AMOUNT]]:\n\n[[INVOICES]]\n\nএখনই পরিশোধ করুন: [[PAY_LINK]]। সাড়া না পেলে বাকিতে মাল দেওয়া বন্ধ হবে এবং হিসাবটি আমাদের আদায় টিমের কাছে যাবে।\n\n[[BUSINESS]] হিসাব বিভাগ'],
  'Promise follow-up': ['আসসালামু আলাইকুম [[NAME]], [[PROMISE_DATE]] তারিখে [[AMOUNT]] পরিশোধের কথা দেওয়ার জন্য ধন্যবাদ। লিংক: [[PAY_LINK]]। [[BUSINESS]]', 'পরিশোধের প্রতিশ্রুতির জন্য ধন্যবাদ',
    'প্রিয় [[NAME]],\n\n[[PROMISE_DATE]] তারিখে পরিশোধের কথা দেওয়ার জন্য ধন্যবাদ। বকেয়া ইনভয়েস:\n\n[[INVOICES]]\n\nমোট [[AMOUNT]]। লিংক: [[PAY_LINK]]\n\nধন্যবাদ,\n[[BUSINESS]] হিসাব বিভাগ'],
  'Broken promise': ['প্রিয় [[NAME]], [[PROMISE_DATE]] তারিখে কথা দেওয়া টাকা পাইনি। [[AMOUNT]] এখনো বকেয়া। আজ কিছু টাকা দিয়ে নতুন তারিখ জানান: [[PAY_LINK]]', 'প্রতিশ্রুত পরিশোধ পাওয়া যায়নি',
    'প্রিয় [[NAME]],\n\n[[PROMISE_DATE]] তারিখে আপনার পরিশোধের কথা ছিল, কিন্তু আমরা পাইনি। মোট [[AMOUNT]] এখনো বকেয়া:\n\n[[INVOICES]]\n\nআজ আংশিক পরিশোধ করে নতুন নির্দিষ্ট তারিখ জানান। লিংক: [[PAY_LINK]]\n\n[[BUSINESS]] হিসাব বিভাগ'] };
const FB = bn ? FB_BN : FB_EN;
const tpl = {}, guards = [];
for (const s of Object.keys(FB)) {
  const m = arr(g.templates).find(t => String(t.stage || '').trim().toLowerCase() === s.toLowerCase()) || {};
  let wa = clip(clean(m.whatsapp), 700), sub = clip(clean(noMoney(m.email_subject)).replace(/\n/g, ' '), 140), body = clip(clean(m.email_body), 2200);
  const okWa = wa.includes('[[NAME]]') && wa.includes('[[AMOUNT]]') && wa.replace(TOK, '').trim().length > 20;
  const okBody = body.includes('[[AMOUNT]]') && body.replace(TOK, '').trim().length > 60;
  if (!okWa) wa = FB[s][0]; if (!sub) sub = FB[s][1]; if (!okBody) body = FB[s][2];
  if (!body.includes('[[INVOICES]]')) body = body.replace(/\n\n/, '\n\n[[INVOICES]]\n\n');
  body = body.replace(/[ \t]*:?[ \t]*\[\[INVOICES\]\][ \t]*[।.,;:]?[ \t]*/, ':\n\n[[INVOICES]]\n\n').replace(/\n{3,}/g, '\n\n');
  if (!body.includes('[[PAY_LINK]]')) body += '\n\n' + (bn ? 'পরিশোধের লিংক: ' : 'Pay here: ') + '[[PAY_LINK]]';
  if (!wa.includes('[[PAY_LINK]]')) wa += ' [[PAY_LINK]]';
  tpl[s] = { whatsapp: wa, subject: sub, body, ai: okWa && okBody };
  if (!(okWa && okBody) && ctx.customers.some(c => c.stage === s)) guards.push(s);
}
const notes = arr(g.notes);
const amt = v => bn ? '৳' + BND(tk(v)) : 'BDT ' + tk(v);
const dt = s => s ? (bn ? niceBn(s) : nice(s)) : '';
const gsm = s => /^[\x20-\x7E\n]*$/.test(s);
const act = ctx.customers.filter(c => c.stage !== 'Not due');
ctx.messages = act.slice(0, 40).map((c, i) => {
  const t = tpl[c.stage]; const link = ctx.pay_base + encodeURIComponent(c.cid);
  const lines = c.invoices.map(x => '- ' + x.inv + (bn ? ' (' + dt(x.due) + ' পরিশোধযোগ্য): ' : ' (due ' + dt(x.due) + '): ') + amt(x.out)).join('\n');
  const days = Math.max(0, c.oldest);
  const fill = (s, inv) => s.replace(/\[\[PAY_LINK\]\](?=[।.,;:!?)])/g, '[[PAY_LINK]] ').replace(/(৳|BDT|Tk\.?|টাকা|taka)\s*\[\[AMOUNT\]\]/gi, '[[AMOUNT]]').replace(/\[\[AMOUNT\]\]\s*(টাকা|taka|tk\.?|BDT)/gi, '[[AMOUNT]]').replace(/\[\[NAME\]\]/g, c.name).replace(/\[\[AMOUNT\]\]/g, amt(c.total)).replace(/\[\[INVOICES\]\]/g, inv).replace(/\[\[DAYS\]\]/g, bn ? BND(days) : String(days))
    .replace(/\[\[DUE_DATE\]\]/g, dt(c.next_due || (c.invoices[0] || {}).due)).replace(/\[\[PROMISE_DATE\]\]/g, dt(c.promise ? c.promise.date : '') || (bn ? 'নির্ধারিত দিনে' : 'the agreed date'))
    .replace(/\[\[PAY_LINK\]\]/g, link).replace(/\[\[BUSINESS\]\]/g, ctx.business).replace(TOK, '').replace(/[ \t]{2,}/g, ' ');
  const short = c.name.length > 22 ? c.name.split(/\s+/).slice(0, 2).join(' ') : c.name;
  let sms;
  if (bn) { sms = short + ', ' + ctx.business + '-এ আপনার বকেয়া ' + amt(c.total) + '।' + (c.stage === 'Final notice' ? ' চূড়ান্ত নোটিশ।' : '') + ' পরিশোধ: ' + link; }
  else { const parts = [short + ': ' + ctx.business + (c.stage === 'Final notice' ? ' FINAL NOTICE.' : ' reminder.'), ' BDT ' + tk(c.total) + (days > 0 ? ' overdue ' + days + 'd' : ' due ' + dt(c.next_due)), ' (' + c.invoices.length + ' inv).', ' Pay: ' + link, ' Thanks'];
    sms = parts.join(''); for (const k of [4, 2]) if (sms.length > 160) { parts[k] = ''; sms = parts.join(''); } if (sms.length > 160) sms = sms.slice(0, 160); }
  const uni = !gsm(sms); const segs = uni ? (sms.length <= 70 ? 1 : Math.ceil(sms.length / 67)) : (sms.length <= 160 ? 1 : Math.ceil(sms.length / 153));
  const n = i < 10 ? notes.find(o => String(o.ref || '').trim().toUpperCase() === 'C' + (i + 1)) : null;
  let note = n ? clip(clean(n.line).replace(/\n/g, ' '), 220) : '';
  if (!note) note = c.stage === 'Broken promise' ? (bn ? 'আগের প্রতিশ্রুতি রাখেননি; আজ আংশিক পরিশোধ ও নতুন তারিখ চান।' : 'Missed the last promise: ask for a part payment today and a new firm date.')
    : c.stage === 'Promise follow-up' ? (bn ? 'প্রতিশ্রুতির কথা মনে করিয়ে দিন ও ধন্যবাদ জানান।' : 'Confirm the promised date and thank them.')
    : c.level === 'High' ? (bn ? 'দীর্ঘদিনের বকেয়া; আজই নির্দিষ্ট তারিখ চান।' : 'Long overdue: ask for a firm date today.') : (bn ? 'ভদ্রভাবে মনে করিয়ে দিন।' : 'Polite reminder; check if anything is wrong with the invoices.');
  return { cid: c.cid, name: c.name, stage: c.stage, level: c.level, total: c.total, link, whatsapp: fill(t.whatsapp, lines.replace(/\n/g, '; ')).replace(/\n+/g, ' '), email_subject: fill(t.subject, ''), email_body: fill(t.body, lines),
    sms, sms_chars: sms.length, sms_segments: segs, sms_unicode: uni, call_note: note, template_from_ai: t.ai };
});
ctx.msg_guards = guards;
"""

PLAN_BRIEF = r"""
const A = Date.parse(ctx.as_of + 'T00:00:00Z');
const days = []; for (let t = A + DAY; t <= A + 7 * DAY; t += DAY) if (wd(t) !== 5 && !HOL[iso(t)]) days.push(iso(t));
const offs = []; for (let t = A + DAY; t <= A + 7 * DAY; t += DAY) if (wd(t) === 5 || HOL[iso(t)]) offs.push({ date: iso(t), why: HOL[iso(t)] || 'Friday' });
const plan = Object.fromEntries(days.map(d => [d, []]));
const CAP = { Visit: 3, Call: 3 };
const cnt = (d, k) => plan[d].filter(x => x.type === k).length;
const put = (d, e) => { plan[d].push(Object.assign({ date: d }, e)); return d; };
const firstFree = (k, from) => days.find(d => d >= (from || days[0]) && cnt(d, k) < CAP[k]);
const GOAL = { 'Final notice': 'Collect in full or a written payment plan', 'Firm': 'Collect at least half today and a date for the rest', 'Broken promise': 'Part payment today and a new firm date',
  'Reminder': 'Get a payment date this week', 'Promise follow-up': 'Confirm the promised payment', 'Friendly': 'Courtesy reminder', 'Due soon': 'Heads-up before the due date' };
const act = ctx.customers.filter(c => c.stage !== 'Not due');
const when = {};
if (days.length) {
  CAP.Call = Math.max(2, Math.ceil(act.filter(c => ['Final notice', 'Firm', 'Broken promise', 'Reminder', 'Friendly'].includes(c.stage)).length / days.length));
  // 1. promise follow-ups on the promise date (or the first working day)
  for (const c of act.filter(c => c.stage === 'Promise follow-up')) { const d = days.includes(c.promise.date) ? c.promise.date : (days.find(x => x >= c.promise.date) || days[0]);
    when[c.cid] = { d: put(d, { type: 'Call', cid: c.cid, name: c.name, area: c.area, phone: c.phone, amount: c.total, stage: c.stage, level: c.level, goal: GOAL[c.stage] }), type: 'Call' }; }
  // 2. visits: big, late or broken-promise accounts, grouped by area so one collector covers one area a day
  const vis = act.filter(c => !when[c.cid] && ['Final notice', 'Firm', 'Broken promise'].includes(c.stage) && c.total >= 50000);
  const areas = {}; for (const c of vis) (areas[c.area] = areas[c.area] || []).push(c);
  const order = Object.entries(areas).sort((a, b) => b[1].reduce((s, c) => s + c.priority, 0) - a[1].reduce((s, c) => s + c.priority, 0));
  let di = 0;
  for (const [area, cs] of order) { for (const c of cs) { while (di < days.length && cnt(days[di], 'Visit') >= CAP.Visit) di++; const d = di < days.length ? days[di] : firstFree('Call');
      if (!d) break; const type = di < days.length ? 'Visit' : 'Call'; when[c.cid] = { d: put(d, { type, cid: c.cid, name: c.name, area, phone: c.phone, amount: c.total, stage: c.stage, level: c.level, goal: GOAL[c.stage] }), type }; }
    if (di < days.length && cnt(days[di], 'Visit') > 0) di++; }
  // 3. calls in priority order
  for (const c of act.filter(c => !when[c.cid] && ['Final notice', 'Firm', 'Broken promise', 'Reminder'].includes(c.stage))) { const d = firstFree('Call'); if (!d) break;
    when[c.cid] = { d: put(d, { type: 'Call', cid: c.cid, name: c.name, area: c.area, phone: c.phone, amount: c.total, stage: c.stage, level: c.level, goal: GOAL[c.stage] }), type: 'Call' }; }
  // 4. messages: friendly and due-soon go out on day 1 by WhatsApp + SMS, with a call later if the amount is large
  for (const c of act.filter(c => !when[c.cid])) { when[c.cid] = { d: put(days[0], { type: 'Message', cid: c.cid, name: c.name, area: c.area, phone: c.phone, amount: c.total, stage: c.stage, level: c.level, goal: GOAL[c.stage] || 'Reminder' }), type: 'Message' };
    if (['Friendly', 'Reminder'].includes(c.stage) && c.total >= 15000 && days.length > 3) { const d = firstFree('Call', days[Math.min(4, days.length - 1)]) || firstFree('Call', days[3]); if (d) put(d, { type: 'Call', cid: c.cid, name: c.name, area: c.area, phone: c.phone, amount: c.total, stage: c.stage, level: c.level, goal: 'Follow up if still unpaid' }); }
    else if (days.length > 2) put(days[days.length - 1], { type: 'Message', cid: c.cid, name: c.name, area: c.area, phone: c.phone, amount: c.total, stage: c.stage, level: c.level, goal: 'Second reminder if still unpaid' }); }
}
const schedule = days.map(d => ({ date: d, day: WDN[wd(Date.parse(d + 'T00:00:00Z'))], items: plan[d].sort((a, b) => ({ Visit: 0, Call: 1, Message: 2 })[a.type] - ({ Visit: 0, Call: 1, Message: 2 })[b.type] || b.amount - a.amount) }));
// cash-flow forecast: next 4 weeks, probability by stage and risk, timed by the planned action
const PROB = { 'Due soon': 0.85, 'Friendly': 0.7, 'Reminder': 0.5, 'Firm': 0.35, 'Final notice': 0.15, 'Broken promise': 0.3, 'Promise follow-up': 0.7, 'Not due': 0.85 };
const LAG = { Visit: 2, Call: 3, Message: 5 };
const flows = [];
for (const c of ctx.customers) {
  if (c.stage === 'Not due') { for (const x of c.invoices) flows.push({ t: Date.parse(x.due + 'T00:00:00Z') + 2 * DAY, v: x.out * 0.85 * (1 - c.risk / 250) }); continue; }
  if (c.stage === 'Promise follow-up') { const pv = Math.min(c.total, c.promise.amount || c.total); flows.push({ t: Date.parse(c.promise.date + 'T00:00:00Z'), v: pv * 0.7 }); flows.push({ t: A + 21 * DAY, v: (c.total - pv) * 0.4 }); continue; }
  const w = when[c.cid]; const t = w ? Date.parse(w.d + 'T00:00:00Z') + LAG[w.type] * DAY : A + 14 * DAY;
  const p = PROB[c.stage] * (1 - c.risk / 250); const first = c.stage === 'Firm' || c.stage === 'Broken promise' ? 0.6 : 1;
  flows.push({ t, v: c.total * p * first }); if (first < 1) flows.push({ t: t + 10 * DAY, v: c.total * p * (1 - first) });
  flows.push({ t: t + 17 * DAY, v: c.total * (1 - p) * 0.15 });   // late tail: some of the doubtful balance still comes in after follow-ups
}
const weeks = [0, 1, 2, 3].map(k => { const a = A + (1 + 7 * k) * DAY, b = a + 7 * DAY; const exp = Math.round(flows.filter(x => x.t >= a && x.t < b).reduce((s, x) => s + x.v, 0));
  return { week: k + 1, from: iso(a), to: iso(b - DAY), expected: exp }; });
const due = [0, 1, 2, 3].map(k => { const a = A + (1 + 7 * k) * DAY, b = a + 7 * DAY; return ctx.customers.reduce((s, c) => s + c.invoices.filter(x => x.days <= 0 && Date.parse(x.due + 'T00:00:00Z') >= a && Date.parse(x.due + 'T00:00:00Z') < b).reduce((q, x) => q + x.out, 0), 0); });
weeks.forEach((w, i) => w.falling_due = due[i]);
const e7 = Math.round(flows.filter(x => x.t > A && x.t <= A + 7 * DAY).reduce((s, x) => s + x.v, 0));
const e28 = weeks.reduce((s, w) => s + w.expected, 0);
const all = schedule.flatMap(d => d.items);
ctx.plan = { days, offs, schedule, weeks, expected_7d: e7, expected_28d: e28, visits: all.filter(x => x.type === 'Visit').length, calls: all.filter(x => x.type === 'Call').length, messages: all.filter(x => x.type === 'Message').length,
  collect_pct: ctx.ageing.total ? Math.round(100 * e28 / ctx.ageing.total) : 0 };
const L = ctx.language === 'Bangla' ? 'Bangla in Bengali script' : 'plain English';
const facts = { customers_with_dues: ctx.ageing.customers, overdue_share_pct: ctx.ageing.overdue_pct, high_risk_customers: ctx.ageing.high, broken_promises: ctx.ageing.broken, promises_this_week: ctx.ageing.promises,
  visits_planned: ctx.plan.visits, calls_planned: ctx.plan.calls, share_of_dues_expected_in_4_weeks_pct: ctx.plan.collect_pct, biggest_buckets: ctx.ageing.buckets.filter(b => b.amount).map(b => b.bucket) };
""" + gbody(
    "`You are the collections assistant for ${ctx.business}, a fictional wholesale business in Dhaka. Write for the owner in ${L}. Facts (for your understanding only): ${JSON.stringify(facts)}.\\nUse these tokens instead of writing any number yourself: [[TOTAL_DUE]], [[OVERDUE]], [[OVER90]], [[EXPECTED_7D]], [[EXPECTED_28D]], [[VISITS]], [[CALLS]], [[BROKEN]], [[HIGH_RISK]] (these four already include their noun, e.g. 'the team makes [[VISITS]] and [[CALLS]]'). Never write a digit, amount or date. No emoji.\\nReturn: summary (3-4 sentences: where the money is stuck, what the team does this week, and what to expect), actions (3-5 items {action (concrete, for the owner, one sentence), why (one short sentence)}) such as credit holds, incentives for early payment, who to visit first, or cleaning up the ledger.`",
    schema=S({"summary": STR, "actions": LIST({"action": STR, "why": STR})}), temp=0.4, fast=True, max_tokens=2500)

PLAN_PARSE = EMOJI_JS + MONEY_STRIP + r"""
if (r && r.error && !r.choices) ctx.models[ctx.models.length - 1] = 'rule-based fallback (free AI busy)';
const g = (r && r.error && !r.choices ? null : gjson(r)) || {};
const bn = ctx.language === 'Bangla';
const TOK = /\[\[[A-Z_]+\]\]/g;
const clean = s => String(s || '').replace(EMOJI, '').split(/(?<=[.!?।])\s+/).filter(x => !/[0-9০-৯]/.test(x.replace(TOK, ''))).join(' ').replace(/\s+/g, ' ').trim();
const amt = v => bn ? '৳' + BND(tk(v)) : 'BDT ' + tk(v);
const nn = v => bn ? BND(v) : String(v);
const fill = s => s.replace(/\[\[TOTAL_DUE\]\]/g, amt(ctx.ageing.total)).replace(/\[\[OVERDUE\]\]/g, amt(ctx.ageing.overdue)).replace(/\[\[OVER90\]\]/g, amt(ctx.ageing.over90))
  .replace(/\[\[EXPECTED_7D\]\]/g, amt(ctx.plan.expected_7d)).replace(/\[\[EXPECTED_28D\]\]/g, amt(ctx.plan.expected_28d)).replace(/\[\[VISITS\]\]/g, bn ? nn(ctx.plan.visits) + 'টি ভিজিট' : ctx.plan.visits + ' visit' + (ctx.plan.visits === 1 ? '' : 's')).replace(/\[\[CALLS\]\]/g, bn ? nn(ctx.plan.calls) + 'টি কল' : ctx.plan.calls + ' call' + (ctx.plan.calls === 1 ? '' : 's'))
  .replace(/\[\[BROKEN\]\]/g, bn ? nn(ctx.ageing.broken) + 'টি ভাঙা প্রতিশ্রুতি' : ctx.ageing.broken + ' broken promise' + (ctx.ageing.broken === 1 ? '' : 's')).replace(/\[\[HIGH_RISK\]\]/g, bn ? nn(ctx.ageing.high) + 'জন উচ্চ ঝুঁকির গ্রাহক' : ctx.ageing.high + ' high-risk customer' + (ctx.ageing.high === 1 ? '' : 's'))
  .replace(/\b(customers?|promises?|visits?|calls?)\s+(customers?|promises?|visits?|calls?)\b/gi, (m, x, y) => x.replace(/s$/, '') === y.replace(/s$/, '') ? x : m).replace(/(গ্রাহক|ভিজিট|কল|প্রতিশ্রুতি)\s+\1/g, '$1').replace(TOK, '');
const rawSum = String(g.summary || '');
let summary = fill(clean(noMoney(rawSum)));
const lead = bn ? ('মোট বকেয়া ' + amt(ctx.ageing.total) + ', যার ' + amt(ctx.ageing.over90) + ' ৯০ দিনের বেশি পুরোনো। আগামী ৭ দিনে আনুমানিক ' + amt(ctx.plan.expected_7d) + ' আদায় হতে পারে।')
  : ('Total dues ' + amt(ctx.ageing.total) + ', of which ' + amt(ctx.ageing.over90) + ' is over 90 days. Expected collections: about ' + amt(ctx.plan.expected_7d) + ' in the next 7 days.');
if (summary.length >= 60 && !summary.includes(amt(ctx.ageing.total))) summary = lead + ' ' + summary;
if (summary.length < 60) summary = bn ? ('মোট বকেয়া ' + amt(ctx.ageing.total) + ', যার মধ্যে মেয়াদোত্তীর্ণ ' + amt(ctx.ageing.overdue) + '। এ সপ্তাহে ' + nn(ctx.plan.visits) + 'টি ভিজিট ও ' + nn(ctx.plan.calls) + 'টি কল। আগামী ৭ দিনে আনুমানিক ' + amt(ctx.plan.expected_7d) + ' আদায় হতে পারে।')
  : ('Total dues ' + amt(ctx.ageing.total) + ', of which ' + amt(ctx.ageing.overdue) + ' is overdue and ' + amt(ctx.ageing.over90) + ' is over 90 days. This week the team makes ' + ctx.plan.visits + ' visits and ' + ctx.plan.calls + ' calls. Expected collections: about ' + amt(ctx.plan.expected_7d) + ' in 7 days and ' + amt(ctx.plan.expected_28d) + ' in 4 weeks.');
let actions = arr(g.actions).slice(0, 5).map(a => ({ action: clip(fill(clean(a.action)), 220), why: clip(fill(clean(a.why)), 200) })).filter(a => a.action.length > 10);
if (!actions.length) actions = bn ? [{ action: 'চূড়ান্ত নোটিশ পর্যায়ের গ্রাহকদের বাকিতে নতুন মাল দেওয়া বন্ধ রাখুন।', why: 'বকেয়া আর না বাড়ানোর জন্য।' }, { action: 'প্রতিশ্রুতি ভঙ্গকারীদের আগে ভিজিট করুন।', why: 'তাদের ঝুঁকি সবচেয়ে বেশি।' }]
  : [{ action: 'Put customers at the final-notice stage on cash-only until they clear the oldest invoice.', why: 'Stops the balance from growing.' }, { action: 'Visit broken-promise accounts first.', why: 'They carry the highest risk.' }, { action: 'Offer a small discount for payment within seven days to friendly-stage customers.', why: 'Brings cash forward cheaply.' }];
ctx.owner = { summary, actions };
"""


def dues():
    hol = json.dumps(HOLIDAYS)
    lib = DUES_LIB.replace("__HOL__", hol)
    code_sub("szCsDuesAgei0001", "CS-D · Dues · 1 Ageing + risk score (code only)",
             "## Sub-workflow 1 · Ageing (deterministic)\nNo AI. For every open invoice: outstanding = amount - paid, days overdue as of the chosen date (Asia/Dhaka), bucket Not due / 1-30 / 31-60 / 61-90 / 90+.\n\nPer customer: total and overdue balance, oldest invoice, last payment, promise status (Upcoming, Due today, Kept, Broken), an explainable **risk score** (age, share over 90 days, broken promise, no recent payment, balance size, promise coming), the **stage** (Due soon, Friendly, Reminder, Firm, Final notice, Promise follow-up, Broken promise) and a priority rank.",
             lib + AGEING_JS, label="Ageing buckets + risk score + stage", note_h=300)
    ai_sub("szCsDuesMsgs0002", "CS-D · Dues · 2 Reminder messages (AI templates, code fills facts + SMS)",
           "## Sub-workflow 2 · Reminders\nThe free LLM never sees a customer name, phone or amount. It writes one WhatsApp and one email template **per stage** (polite to firm, Bangla or English) with tokens, plus an anonymous call-script line for the top customers.\n\n**Code** drops any sentence where the model wrote a digit, falls back to tested templates, then fills name, amount, invoice list, dates and a payment link, and builds the SMS (160 GSM characters in English, segment count for Bangla Unicode).",
           MSG_BRIEF.replace("__STAGES__", json.dumps(STAGES)), lib + MSG_PARSE, note_h=300)
    ai_sub("szCsDuesPlan0003", "CS-D · Dues · 3 7-day collection plan + cash forecast (code) + owner summary (AI)",
           "## Sub-workflow 3 · Plan\n**Code** builds a 7-day schedule (Saturday to Thursday, Fridays and public holidays skipped): promise follow-ups on the promised day, visits for large late accounts grouped by area (3 a day), calls in priority order (8 a day), WhatsApp + SMS for friendly reminders. Then a 4-week cash-flow forecast: each balance x a collection probability by stage and risk, timed by the planned action.\n\nThe free LLM writes the owner summary and actions with number tokens only; code inserts the real figures.",
           lib + PLAN_BRIEF, lib + PLAN_PARSE, note_h=300)

    wf = WF("CASE D · AI Dues Collection & Payment Reminder Agent (public demo · main)", "szCsDuesMain0001")
    arch_note(wf, "## AI Dues Collection & Payment Reminder Agent\nEntry points: custom web UI `GET /webhook/dues-collection`, its JSON API `POST /webhook/dues-collection-api`, and the public n8n form `/form/demo-dues-collection` (separate form-entry workflow).\n\nStart (CSV parse, dates, rate limit) → **SW1** ageing buckets, risk score and stage (code) → **SW2** reminder templates per stage (AI, no customer data) filled by code + SMS → **SW3** 7-day visit/call plan and 4-week cash forecast (code) + owner summary (AI) → dashboard.\n\nIn production: the ledger comes from Tally, a POS or Google Sheets every morning, WhatsApp/SMS go out through an approved gateway after one tap, and paid invoices close automatically from bKash/Nagad/bank webhooks. Fictional data · free models.", h=380)
    calls = [("SW1 · Ageing + risk (code)", "szCsDuesAgei0001"), ("SW2 · Reminder messages", "szCsDuesMsgs0002"), ("SW3 · Plan + forecast", "szCsDuesPlan0003")]
    multi_main(wf, "dues-collection", "dues-collection-api", ui_e.dues_html(N8N_URL + "/webhook/dues-collection-api", GH + REPO_DUES), DUES_START.replace("__SAMPLE_REF__", ui_e.SAMPLE_REF), calls, r"""
const a = ctx.ageing, pl = ctx.plan;
const m = v => 'BDT ' + Math.round(v).toLocaleString('en-IN');
const result = { business: ctx.business, as_of: ctx.as_of, shifted: ctx.shifted, language: ctx.language, ageing: a, customers: ctx.customers, messages: ctx.messages, plan: pl, owner: ctx.owner, msg_guards: ctx.msg_guards, truncated: ctx.truncated, engine, seconds };
const LC = { High: '#d93a3f', Medium: '#c27c0e', Low: '#1f9d55' };
const html = '<div style="text-align:center">' + BADGE('Total dues ' + m(a.total), '#0a84ff') + ' ' + BADGE('Overdue ' + a.overdue_pct + '%', '#c27c0e') + ' ' + BADGE('Expected in 7 days ' + m(pl.expected_7d), '#1f9d55') + '</div>' +
  '<div ' + CARD + '><b>Owner summary · ' + esc(ctx.business) + ' · as of ' + esc(ctx.as_of) + '</b>' + P(esc(ctx.owner.summary)) + UL(ctx.owner.actions.map(x => x.action + ' ' + x.why)) +
  TABLE(a.buckets.map(b => [b.bucket === 'Not due' ? 'Not yet due' : b.bucket + ' days overdue', m(b.amount) + ' · ' + b.customers + ' customers'])) + '</div>' +
  '<div ' + CARD + '><b>Customers by priority</b>' + GRID(['Customer', 'Due', 'Oldest', 'Risk', 'Stage'], ctx.customers.slice(0, 25).map(c => [esc(c.name) + '<br><small>' + esc(c.area) + '</small>', m(c.total), c.oldest > 0 ? c.oldest + ' days' : 'not due', '<b style="color:' + LC[c.level] + '">' + c.risk + ' ' + c.level + '</b>', esc(c.stage) + (c.promise && c.promise.status ? '<br><small>promise ' + esc(c.promise.status) + '</small>' : '')])) + '</div>' +
  '<div ' + CARD + '><b>7-day plan</b>' + pl.schedule.map(d => H(esc(d.day + ' ' + d.date) + ' · ' + d.items.length + ' actions') + UL(d.items.map(x => x.type + ': ' + x.name + ' (' + x.area + ', ' + m(x.amount) + ') ' + x.goal))).join('') + '</div>' +
  ctx.messages.slice(0, 3).map(x => '<div ' + CARD + '><b>Reminder · ' + esc(x.name) + ' · ' + esc(x.stage) + '</b>' + H('WhatsApp') + P(esc(x.whatsapp)) + H('SMS · ' + x.sms_chars + ' chars, ' + x.sms_segments + ' segment' + (x.sms_segments > 1 ? 's' : '')) + P(esc(x.sms)) + H('Email') + P(nl2br('Subject: ' + x.email_subject + '\n\n' + x.email_body)) + '</div>').join('') +
  '<div ' + CARD + '><b>Cash-flow forecast</b>' + TABLE(pl.weeks.map(w => ['Week ' + w.week + ' (' + w.from + ' to ' + w.to + ')', m(w.expected)])) + '</div>' +
  P('<small>Ageing chart, every reminder, the schedule board and CSV export: <a href="https://n8n.saizul.com/webhook/dues-collection">open the custom dashboard</a>.</small>') + FOOT;""")
    wf.dump()
    form_entry("szCsDuesForm0001", "CS-D · Dues · Form entry (public n8n form)", "szCsDuesMain0001", "AI Dues Collection & Payment Reminder Agent · live demo",
               "Paste your customer ledger as CSV (fictional data). Five connected n8n workflows age every invoice into 0-30 / 31-60 / 61-90 / 90+ buckets, score each customer, write polite-to-firm reminders in Bangla or English (WhatsApp, SMS, email), plan a 7-day call and visit schedule and forecast collections. The free AI never sees names, phones or amounts. A sample ledger for a fictional Dhaka wholesaler is pre-filled and its dates are moved to today.\n\nCharts, all reminders and CSV export in the custom dashboard: " + N8N_URL + "/webhook/dues-collection",
               "demo-dues-collection", [
                   field("Your business name (fictional)", "business", extra={"defaultValue": "Karwan Bazar Wholesale"}),
                   field("Customer ledger (CSV)", "csv", "textarea", required=True, extra={"defaultValue": ui_e.SAMPLE_LEDGER}),
                   field("Reminders in", "language", "dropdown", options=["Bangla", "English"]),
                   field("As-of date (YYYY-MM-DD, empty = today)", "as_of", placeholder="empty = today"),
               ], "Plan collections", "Collection plan ready")
    return wf.id


ALL = {"contract": contract, "dues": dues}

def soften_fallbacks():
    """If both free providers fail (Groq rate limit + OpenRouter error), let the code guards answer instead of failing the run."""
    import glob, os
    for fn in glob.glob(os.path.join(OUT, "szCs[CD][nu][te][rs]*.json")):
        w = json.load(open(fn))
        ch = False
        for n in w["nodes"]:
            if n["name"].endswith("· fallback"):
                n["onError"] = "continueRegularOutput"; ch = True
        if ch:
            json.dump(w, open(fn, "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    for k in sys.argv[1:] or list(ALL):
        ALL[k]()
    soften_fallbacks()
    print("built", sys.argv[1:] or list(ALL), "into", OUT)

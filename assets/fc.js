/* Fixicash calculators — all in the browser */
{
const $ = s => document.querySelector(s), $$ = s => document.querySelectorAll(s);
const n = el => { const v = parseFloat((el && el.value || '').replace(/,/g, '')); return isFinite(v) ? v : 0; };
const inr = (x, d = 0) => { const neg = x < 0; x = Math.abs(x); return (neg ? '-' : '') + '₹' + x.toLocaleString('en-IN', { minimumFractionDigits: d, maximumFractionDigits: d }); };
const esc = t => String(t).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const bind = (ids, fn) => { ids.forEach(i => { const e = document.getElementById(i); if (e) e.addEventListener('input', fn); }); fn(); };
const dl = rows => '<dl>' + rows.map(([a, b]) => `<dt>${a}</dt><dd>${b}</dd>`).join('') + '</dl>';

/* gold jewellery */
const J = $('[data-tool="jewel"]');
if (J) {
  const rates = { 24: +J.dataset.r24, 22: +J.dataset.r22, 18: +J.dataset.r18 };
  $('#jk').addEventListener('change', () => { $('#jr').value = rates[$('#jk').value]; calc(); });
  function calc() {
    const w = n($('#jw')), r = n($('#jr')) / 10, metal = w * r;
    const mk = $('#jmt').value === 'pct' ? metal * n($('#jm')) / 100 : w * n($('#jm'));
    const hm = n($('#jh')), gst = (metal + mk) * 0.03, tot = metal + mk + hm + gst;
    $('#jout').innerHTML = `<div class="bl">कुल कीमत (लगभग)</div><div class="big">${inr(tot)}</div>` +
      dl([['सोने की कीमत (' + w + ' ग्राम × ' + inr(r) + ')', inr(metal)], ['मेकिंग चार्ज', inr(mk)], ['हॉलमार्क', inr(hm)], ['GST 3%', inr(gst)], ['प्रति ग्राम असली कीमत', inr(w ? tot / w : 0)]]) +
      `<p class="note">बेचते समय मेकिंग चार्ज और GST वापस नहीं मिलते; सिर्फ़ सोने की कीमत (कटौती के बाद) मिलती है।</p>`;
  }
  bind(['jw', 'jr', 'jm', 'jh', 'jmt'], calc);
}

/* budget 50-30-20 */
if ($('[data-tool="budget"]')) bind(['bi', 'b1', 'b2', 'b3', 'b4'], () => {
  const inc = n($('#bi')), need = n($('#b1')) + n($('#b2')), want = n($('#b3')), save = n($('#b4')), left = inc - need - want - save;
  const row = (lab, have, pct) => { const ideal = inc * pct / 100, p = inc ? Math.min(100, have / inc * 100) : 0;
    return `<div style="margin-top:12px"><div style="display:flex;justify-content:space-between;font-weight:700"><span>${lab}</span><span>${inr(have)} / ${inr(ideal)}</span></div><div class="bar"><i style="width:${p}%"></i></div></div>`; };
  const tip = save / (inc || 1) >= .2 ? '<span class="ok">बचत 20% या ज़्यादा: बहुत बढ़िया।</span>' : `<span class="bad">बचत ${inc ? Math.round(save / inc * 100) : 0}% है। 20% (${inr(inc * .2)}) तक ले जाने की कोशिश करें।</span>`;
  $('#bout').innerHTML = `<div class="bl">बचा हुआ पैसा (बिना हिसाब का)</div><div class="big">${inr(left)}</div>` + row('ज़रूरी (50% तक)', need, 50) + row('शौक़ (30% तक)', want, 30) + row('बचत (20% से ज़्यादा)', save, 20) + `<p style="margin-top:10px">${tip}</p>`;
});

/* bill split */
const SP = $('#sp-rows');
if (SP) {
  const add = (nm = '', amt = '') => { const d = document.createElement('div'); d.className = 'row'; d.innerHTML = `<label>नाम<input class="sn" value="${esc(nm)}" placeholder="नाम"></label><label>कितना दिया (₹)<input class="sa" type="number" value="${esc(amt)}"></label><span></span><button type="button" aria-label="हटाएँ">×</button>`;
    d.querySelector('button').onclick = () => { d.remove(); calc(); }; d.querySelectorAll('input').forEach(i => i.oninput = calc); SP.appendChild(d); };
  function calc() {
    const P = [...SP.querySelectorAll('.row')].map((r, i) => ({ n: r.querySelector('.sn').value.trim() || ('व्यक्ति ' + (i + 1)), a: n(r.querySelector('.sa')) }));
    if (!P.length) { $('#sout').innerHTML = ''; return; }
    const tot = P.reduce((s, p) => s + p.a, 0), each = tot / P.length;
    const cr = P.map(p => ({ n: p.n, b: p.a - each })).filter(p => p.b > .5).sort((a, b) => b.b - a.b), db = P.map(p => ({ n: p.n, b: each - p.a })).filter(p => p.b > .5).sort((a, b) => b.b - a.b);
    const tx = []; let i = 0, j = 0;
    while (i < db.length && j < cr.length) { const x = Math.min(db[i].b, cr[j].b); tx.push(`<li><b>${esc(db[i].n)}</b> → <b>${esc(cr[j].n)}</b>: ${inr(Math.round(x))}</li>`); db[i].b -= x; cr[j].b -= x; if (db[i].b < .5) i++; if (cr[j].b < .5) j++; }
    $('#sout').innerHTML = `<div class="bl">कुल ख़र्च ${inr(tot)} · हर व्यक्ति का हिस्सा</div><div class="big">${inr(Math.round(each))}</div>` + (tx.length ? `<p style="margin-top:12px;font-weight:700">ऐसे हिसाब बराबर करें:</p><ul style="padding-left:20px;margin-top:6px">${tx.join('')}</ul>` : '<p class="ok" style="margin-top:10px">हिसाब पहले से बराबर है।</p>');
  }
  [['राहुल', 3000], ['प्रिया', 1200], ['अमन', 0]].forEach(x => add(...x)); $('#sp-add').onclick = () => { add(); calc(); }; calc();
}

/* discount */
if ($('[data-tool="disc"]')) bind(['dm', 'd1', 'd2', 'd3'], () => {
  const m = n($('#dm')), a = m * (1 - n($('#d1')) / 100), b = a * (1 - n($('#d2')) / 100), fin = Math.max(0, b - n($('#d3'))), sv = m - fin;
  $('#dout').innerHTML = `<div class="bl">आपको देना है</div><div class="big">${inr(fin)}</div>` + dl([['कुल बचत', inr(sv)], ['असली कुल छूट', (m ? (sv / m * 100).toFixed(1) : 0) + '%'], ['पहली छूट के बाद', inr(a)], ['Extra छूट के बाद', inr(b)]]) +
    (n($('#d2')) ? `<p class="note">${n($('#d1'))}% + ${n($('#d2'))}% का मतलब ${(n($('#d1')) + n($('#d2')))}% नहीं, असल में ${(100 - (100 - n($('#d1'))) * (100 - n($('#d2'))) / 100).toFixed(1)}% होता है।</p>` : '');
});

/* unit price */
const UP = $('#up-rows');
if (UP) {
  const add = (q = '', u = 'kg', p = '') => { const d = document.createElement('div'); d.className = 'row';
    d.innerHTML = `<label>मात्रा<input class="uq" type="number" value="${esc(q)}"></label><label>इकाई<select class="uu"><option value="kg">kg</option><option value="g">ग्राम</option><option value="l">लीटर</option><option value="ml">ml</option><option value="pc">पीस</option></select></label><label>कीमत (₹)<input class="up" type="number" value="${esc(p)}"></label><button type="button" aria-label="हटाएँ">×</button>`;
    d.querySelector('.uu').value = u; d.querySelector('button').onclick = () => { d.remove(); calc(); }; d.querySelectorAll('input,select').forEach(i => i.oninput = calc); UP.appendChild(d); };
  function calc() {
    const k = { kg: 1, g: .001, l: 1, ml: .001, pc: 1 }, lab = { kg: 'kg', g: 'kg', l: 'लीटर', ml: 'लीटर', pc: 'पीस' };
    const R = [...UP.querySelectorAll('.row')].map((r, i) => { const q = n(r.querySelector('.uq')), u = r.querySelector('.uu').value, p = n(r.querySelector('.up')); return { i: i + 1, q, u, p, per: q ? p / (q * k[u]) : Infinity, l: lab[u] }; }).filter(x => isFinite(x.per));
    if (!R.length) { $('#uout').innerHTML = ''; return; }
    const best = R.reduce((a, b) => b.per < a.per ? b : a);
    $('#uout').innerHTML = `<div class="bl">सबसे सस्ता</div><div class="big">पैक ${best.i}: ${inr(best.per, 2)} / ${best.l}</div>` + dl(R.map(x => [`पैक ${x.i} (${x.q} ${x.u}, ${inr(x.p)})`, `${inr(x.per, 2)} / ${x.l}` + (x === best ? ' ✓' : ` (+${((x.per / best.per - 1) * 100).toFixed(0)}%)`)]));
  }
  add(1, 'kg', 220); add(5, 'kg', 1050); $('#up-add').onclick = () => { add(); calc(); }; calc();
}

/* trip fuel */
if ($('[data-tool="trip"]')) bind(['tk', 'tm', 'tf', 'tc', 'tp', 'tt'], () => {
  const o = $('#tc').selectedOptions[0], pr = +(($('#tf').value === 'p') ? o.dataset.p : o.dataset.d), km = n($('#tk')), mil = n($('#tm')) || 1;
  const one = km / mil * pr, rt = one * 2 + n($('#tt')), ppl = Math.max(1, n($('#tp')));
  $('#tout').innerHTML = `<div class="bl">आना-जाना कुल ख़र्च</div><div class="big">${inr(rt)}</div>` + dl([['एक तरफ़ fuel', inr(one)], ['Fuel लगेगा (आना-जाना)', (km * 2 / mil).toFixed(1) + ' लीटर'], ['आज का भाव', inr(pr, 2) + ' / लीटर'], ['प्रति व्यक्ति', inr(rt / ppl)], ['प्रति km', inr(pr / mil, 2)]]);
});

/* EMI vs cash */
if ($('[data-tool="emi"]')) bind(['ep', 'ec', 'en', 'ef', 'er'], () => {
  const P = n($('#ep')), N = Math.max(1, n($('#en'))), r = n($('#er')) / 1200, emi = r ? P * r * Math.pow(1 + r, N) / (Math.pow(1 + r, N) - 1) : P / N;
  const interest = emi * N - P, gst = interest * .18, fee = n($('#ef')) * 1.18, emiCost = P + gst + fee, cash = P - n($('#ec')), diff = emiCost - cash;
  $('#eout').innerHTML = `<div class="bl">${diff > 0 ? 'कैश/UPI सस्ता पड़ेगा' : 'EMI सस्ता पड़ेगा'}</div><div class="big">${inr(Math.abs(diff))} ${diff > 0 ? 'की बचत कैश में' : 'की बचत EMI में'}</div>` +
    dl([['No-cost EMI में कुल (ब्याज पर GST + fee के साथ)', inr(emiCost)], ['कैश/UPI में कुल', inr(cash)], ['हर महीने EMI (लगभग)', inr(P / N)], ['ब्याज पर 18% GST', inr(gst)], ['Processing fee + GST', inr(fee)]]);
});

/* USD converter */
const FX = $('[data-tool="fx"]');
if (FX) {
  const rate = +FX.dataset.rate; let lock = false;
  const show = () => { const usd = n($('#fu')), m = n($('#fm')); const card = usd * rate * (1 + m / 100 * 1.18);
    $('#fout').innerHTML = dl([['Interbank भाव पर', inr(usd * rate, 2)], ['Card से ख़र्च पर (markup + GST)', inr(card, 2)], ['Card पर extra', inr(card - usd * rate, 2)]]); };
  $('#fu').addEventListener('input', () => { if (lock) return; lock = true; $('#fr').value = (n($('#fu')) * rate).toFixed(2); lock = false; show(); });
  $('#fr').addEventListener('input', () => { if (lock) return; lock = true; $('#fu').value = (n($('#fr')) / rate).toFixed(2); lock = false; show(); });
  $('#fm').addEventListener('input', show); show();
}
}

/* Entry point, loaded last: method-note icons, then load data/site.json and data/companies.json and call start(). */
"use strict";
/* method notes: info icon + chevron around the translated label */
document.querySelectorAll(".mnote summary").forEach(s => {
  s.insertAdjacentHTML("afterbegin", '<svg class="i" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" aria-hidden="true"><circle cx="8" cy="8" r="6.4"/><path d="M8 7.3v3.9M8 4.9v.05"/></svg>');
  s.insertAdjacentHTML("beforeend", '<svg class="chev" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 4.5 6 7.5l3-3"/></svg>');
});

/* ---------- data ---------- */
const loading = document.getElementById("loading");
loading.textContent = t("loading", { kb: 0 });
async function getJSON(url) {
  const r = await loadAsset(url);
  if (!r.ok) throw new Error(`${url}: ${r.status}`);
  const reader = r.body.getReader(); let got = 0; const chunks = [];
  for (;;) { const { done, value } = await reader.read(); if (done) break; chunks.push(value); got += value.length; loading.textContent = t("loading", { kb: Math.round(got / 1024) }); }
  const all = new Uint8Array(got); let o = 0; for (const c of chunks) { all.set(c, o); o += c.length; }
  return JSON.parse(new TextDecoder().decode(all));
}
Promise.all([getJSON("data/site.json"), getJSON("data/companies.json"), getJSON("data/s5.json")]).then(([site, cos, analysis]) => {
  loading.hidden = true;
  start(site, cos, analysis);
  reportNav.start();
}).catch(err => { loading.textContent = t("load_err", { e: err.message }); });

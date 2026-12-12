/* Shared helpers: root element, motion preference, number formats, company display names, storage, share-price index loader. */
"use strict";
// The portable review copy carries the identical JSON files as inert text.
function loadAsset(path) {
  const packed = document.getElementById("asset-"+path);
  return packed ? Promise.resolve(new Response(packed.textContent,{headers:{"Content-Type":"application/json"}})) : fetch(path);
}
const root = document.documentElement;
const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches ||
  new URLSearchParams(location.search).get("motion")==="reduce";
if(reduce)root.classList.add("reduce-motion");
const DUR = reduce ? 0 : 800;
const fmtPct = (v, d = 1) => v == null ? "–" : `${(+v).toFixed(d)}%`;
const fmtInt = d3.format(",");
const tok = n => getComputedStyle(root).getPropertyValue(n).trim();
const cat = i => `var(--cat-${i})`;
// Display names for incident companies (official capitalisation; SEC conformed names are upper case or legal forms)
const CO_NAME = { VFC: "VF Corporation", FAF: "First American Financial", MSFT: "Microsoft", HPE: "Hewlett Packard Enterprise", SSB: "SouthState", PRU: "Prudential Financial", UNH: "UnitedHealth Group", COR: "Cencora", OSUR: "OraSure Technologies", DBX: "Dropbox", BDN: "Brandywine Realty Trust", SAH: "Sonic Automotive", T: "AT&T", HAL: "Halliburton", DNUT: "Krispy Kreme", NPK: "National Presto Industries", ST: "Sensata Technologies", CNDT: "Conduent", NUE: "Nucor", COIN: "Coinbase", UNFI: "United Natural Foods", FFIV: "F5", CPNG: "Coupang", UFPT: "UFP Technologies", SYK: "Stryker", WST: "West Pharmaceutical Services", STLN: "Starling Oncology", IRTC: "iRhythm", EGHT: "8x8", AHCO: "AdaptHealth", AMGN: "Amgen", NUTX: "Nutex Health", BSX: "Boston Scientific", ASTH: "Astrana Health" };
const coName = (tk, raw) => CO_NAME[tk] || raw;
const store = { get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }, set(k, v) { try { localStorage.setItem(k, v); } catch (e) {} } };
// Daily closes built locally into data/prices/ by scripts/fetch_prices.py. The published page cannot
// load live quotes or outside widgets (CSP), so only these static files are read; index.json lists them.
const PRICES = { idx: null, got: {},
  index() { return this.idx || (this.idx = loadAsset("data/prices/index.json").then(r => r.ok ? r.json() : {}).catch(() => ({}))); },
  get(tk) { return this.got[tk] || (this.got[tk] = this.index().then(ix => (ix.series || []).includes(tk) ? loadAsset(`data/prices/${tk}.json`).then(r => r.ok ? r.json() : null).catch(() => null) : null)); },
  case(id) { const k = "case:" + id; return this.got[k] || (this.got[k] = this.index().then(ix => (ix.cases || []).includes(id) ? loadAsset(`data/prices/${id}.json`).then(r => r.ok ? r.json() : null).catch(() => null) : null)); } };

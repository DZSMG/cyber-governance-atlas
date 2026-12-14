/* Language state, the K number table, plural(), t(), applyText() and setLang(). */
"use strict";
const initialLang = new URLSearchParams(location.search).get("lang");
let lang = (["zh", "en"].includes(initialLang) && initialLang) || store.get("cga-lang") || ((navigator.language || "").toLowerCase().startsWith("zh") ? "zh" : "en");
const K = {};
/* English count agreement. plural(1, "filing") → "filing", plural(2, "company", "companies") → "companies".
   Copy strings write "{n} {n|company|companies}"; the word follows the value of n (numbers or formatted strings such as "1,204"
   or "−1"). Exactly 1 (or −1) is singular, everything else (0, 2, 1.5, "–") plural. Verbs agree the same way: "{n|says|say}". */
const plural = (n, one, many) => {
  const x = typeof n === "number" ? n : parseFloat(String(n).replace(/[,\s+%]/g, "").replace("−", "-"));
  return Math.abs(x) === 1 ? one : (many != null && many !== "" ? many : one + "s");
};
const pluralTokens = (s, get) => s.replace(/\{(\w+)\|([^|{}]*)(?:\|([^|{}]*))?\}/g, (m, k, one, many) => plural(get(k), one, many));
const t = (key, vars) => {
  let s = T[lang][key]; if (s == null) s = T.en[key]; if (typeof s !== "string") return s;
  s = pluralTokens(s, k => (vars && vars[k] != null) ? vars[k] : K[k]);
  return s.replace(/\{(\w+)\}/g, (m, k) => { const v = (vars && vars[k] != null) ? vars[k] : K[k]; return v == null ? "…" : v; });
};
function applyText() {
  root.dataset.lang = lang; root.lang = lang === "zh" ? "zh-CN" : "en";
  document.querySelectorAll("[data-i18n]").forEach(el => { el.innerHTML = t(el.dataset.i18n); });
  document.querySelectorAll("[data-v]").forEach(el => { if (K[el.dataset.v] != null) el.textContent = K[el.dataset.v]; });
  document.getElementById("q").placeholder = t("search_ph");
  document.querySelectorAll(".seg [data-lang]").forEach(b => b.setAttribute("aria-pressed", b.dataset.lang === lang));
  document.title = t("brand") + " · v2.5";
  syncThemeBtn();
}
const redraws = [];
let langSequence=0;
function setLang(l) {
  if (l === lang) return;
  // Translation changes the height of earlier sections. Keep the active chart in view.
  const reading = !location.hash.startsWith("#case/") && (reportNav.chosen() || [...document.querySelectorAll(".scrolly .step.on")].find(step=>{
    const r=step.getBoundingClientRect(),stage=step.closest(".scrolly").querySelector(".stage").getBoundingClientRect();
    return stage.top<innerHeight*.5 && stage.bottom>80 && r.top<innerHeight && r.bottom>0;
  }));
  const selected=document.activeElement;
  if(reading){setAway(false);holdHeader(900);}
  const token=++langSequence;
  lang = l; store.set("cga-lang", l); reportNav.update({lang:l});
  const refresh=()=>{
    if(token!==langSequence)return;
    applyText(); redraws.forEach(f => f());
    document.body.classList.remove("switching");
    if(reading){
      const align=()=>{
        if(token!==langSequence || location.hash.startsWith("#case/"))return;
        setAway(false);holdHeader(900);
        reading.dispatchEvent(new Event("restore-reading"));
      };
      align();
      requestAnimationFrame(align);
    }
    if(/^#(base-|evidence-)/.test(location.hash)&&!reading)reportNav.restore(undefined,false,false);
    if(selected?.matches("button[data-lang]") && document.activeElement===document.body)selected.focus({preventScroll:true});
  };
  if (reduce) { refresh(); return; }
  document.body.classList.add("switching");
  setTimeout(refresh, 200);
}
document.querySelectorAll(".seg [data-lang]").forEach(b => b.addEventListener("click", () => setLang(b.dataset.lang)));

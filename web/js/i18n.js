/* Language state, the K number table, plural(), t(), applyText() and setLang(). DESIGN.md §5.2 and §5.4. */
"use strict";
let lang = store.get("cga-lang") || ((navigator.language || "").toLowerCase().startsWith("zh") ? "zh" : "en");
const K = {};
/* English count agreement (DESIGN.md §5.4). plural(1, "filing") → "filing", plural(2, "company", "companies") → "companies".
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
  document.title = t("brand");
  syncThemeBtn();
}
const redraws = [];
function setLang(l) {
  if (l === lang) return;
  lang = l; store.set("cga-lang", l);
  if (reduce) { applyText(); redraws.forEach(f => f()); return; }
  document.body.classList.add("switching");
  setTimeout(() => { applyText(); redraws.forEach(f => f()); document.body.classList.remove("switching"); }, 200);
}
document.querySelectorAll(".seg [data-lang]").forEach(b => b.addEventListener("click", () => setLang(b.dataset.lang)));

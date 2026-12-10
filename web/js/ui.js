/* Theme toggle, reveal-on-scroll and the header progress bar and chapter highlight. */
"use strict";
/* ---------- theme ---------- */
const darkMQ = window.matchMedia("(prefers-color-scheme: dark)");
const savedTheme = store.get("cga-theme");
if (savedTheme === "light" || savedTheme === "dark") root.dataset.theme = savedTheme;
const themeNow = () => root.dataset.theme || (darkMQ.matches ? "dark" : "light");
function syncThemeBtn() {
  root.dataset.themeNow = themeNow();
  const b = document.getElementById("themeBtn");
  const label = t(themeNow() === "dark" ? "theme_to_light" : "theme_to_dark");
  b.setAttribute("aria-label", label); b.title = label;
}
document.getElementById("themeBtn").addEventListener("click", () => {
  const next = themeNow() === "dark" ? "light" : "dark";
  root.dataset.theme = next; store.set("cga-theme", next); syncThemeBtn();
});
const themeHooks = [];
const rerunTheme = () => { syncThemeBtn(); themeHooks.forEach(f => f()); };
darkMQ.addEventListener("change", rerunTheme);
new MutationObserver(rerunTheme).observe(root, { attributes: true, attributeFilter: ["data-theme"] });
applyText();

/* ---------- page reveal: content is visible at rest; only blocks below the fold start hidden ---------- */
const revealEls = [...document.querySelectorAll(".reveal")];
if (!reduce && "IntersectionObserver" in window) {
  const vh = window.innerHeight;
  revealEls.forEach(el => { if (el.getBoundingClientRect().top > vh * 0.92) el.classList.add("pre"); });
  const ro = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.remove("pre"); ro.unobserve(e.target); } }), { rootMargin: "0px 0px -8% 0px" });
  revealEls.forEach(el => ro.observe(el));
}

/* ---------- header progress + section highlight ---------- */
const progress = document.getElementById("progress");
const tocLinks = [...document.querySelectorAll(".toc a")];
const chapters = tocLinks.map(a => document.querySelector(a.getAttribute("href")));
function onScroll() {
  const h = root;
  progress.style.transform = `scaleX(${Math.min(1, h.scrollTop / (h.scrollHeight - h.clientHeight))})`;
  let cur = -1;
  chapters.forEach((c, i) => { if (c && c.getBoundingClientRect().top < window.innerHeight * 0.4) cur = i; });
  tocLinks.forEach((a, i) => a.classList.toggle("on", i === cur));
  // narrow screens show the section links as a sideways strip: keep the current one in view
  if (cur !== tocCur) {
    tocCur = cur;
    const nav = tocLinks[0] && tocLinks[0].parentElement, a = tocLinks[cur];
    if (a && nav.scrollWidth > nav.clientWidth + 1) nav.scrollTo({ left: a.offsetLeft - nav.offsetLeft - 12, behavior: reduce ? "auto" : "smooth" });
  }
}
let tocCur = -1;
window.addEventListener("scroll", onScroll, { passive: true });
onScroll();

/* ---------- collapsed navigation and the header that steps aside (<= 900px) ---------- */
const header = document.querySelector("header.top");
const menuBtn = document.getElementById("menuBtn");
const menuScrim = document.getElementById("menuScrim");
const nav = header.querySelector(".toc");
const curSec = document.getElementById("curSec");
const phoneNav = window.matchMedia("(max-width: 900px)");
const menuIsOpen = () => header.classList.contains("menu-open");
const menuLabel = () => menuBtn.setAttribute("aria-label", t(menuIsOpen() ? "menu_close" : "menu_open"));
const setAway = on => { header.classList.toggle("away", on); root.classList.toggle("hdr-away", on); };
function setMenu(open, focusButton) {
  header.classList.toggle("menu-open", open);
  menuScrim.classList.toggle("on", open);
  menuBtn.setAttribute("aria-expanded", open);
  document.querySelectorAll("body > main, body > .skip-link").forEach(el => { el.inert = open; });
  menuLabel();
  if (open) { setAway(false); (nav.querySelector("a.on") || nav.querySelector("a")).focus(); }
  else if (focusButton) menuBtn.focus();
}
menuBtn.addEventListener("click", () => setMenu(!menuIsOpen(), true));
menuScrim.addEventListener("click", () => setMenu(false, true));
document.addEventListener("keydown", e => { if (e.key === "Escape" && menuIsOpen()) setMenu(false, true); });
phoneNav.addEventListener("change", () => { setAway(false); if (menuIsOpen()) setMenu(false); });
let lastY = window.scrollY, run = 0, hold = 0;
// jumping to a section scrolls the page by itself: keep the header where it is until that settles
const holdHeader = ms => { hold = Date.now() + ms; run = 0; };
header.addEventListener("click", e => { if (e.target.closest("a")) { if (menuIsOpen()) setMenu(false); setAway(false); holdHeader(900); } });
window.addEventListener("hashchange", () => { setAway(false); holdHeader(900); });
window.addEventListener("scroll", () => {
  const y = window.scrollY, d = y - lastY; lastY = y;
  if (!phoneNav.matches || menuIsOpen() || root.classList.contains("cv-open")) return;
  if (Date.now() < hold) { hold = Math.max(hold, Date.now() + 150); return; }
  if (y < 120) { setAway(false); run = 0; return; }
  const a = document.activeElement;
  if (header.contains(a) && a.matches(":focus-visible")) return;
  run = (d > 0) === (run > 0) ? run + d : d;
  if (run > 60) setAway(true);
  else if (run < -20) setAway(false);
}, { passive: true });
function syncCurSec() {
  const a = nav.querySelector("a.on");
  curSec.textContent = a ? a.textContent : "";
  header.classList.toggle("has-sec", !!a);
}
new MutationObserver(syncCurSec).observe(nav, { subtree: true, attributes: true, attributeFilter: ["class"], childList: true, characterData: true });
new MutationObserver(menuLabel).observe(root, { attributes: true, attributeFilter: ["data-lang"] });
syncCurSec();
menuLabel();

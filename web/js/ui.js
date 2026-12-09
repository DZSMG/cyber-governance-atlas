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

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
  document.getElementById("cvTheme")?.setAttribute("aria-label",label);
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
  if (header.contains(a) && a.matches(":focus-visible,button[data-lang]")) return;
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

// Shared routes for the report. Case overlays retain their own history and focus.
const reportNav=(()=>{
  const steps=new Map();
  let ready=false,revision=0;
  // Browser focus and translation can scroll the document without a reading gesture.
  let selectedStep=null;
  function release(){selectedStep=null;}
  for(const event of ["wheel","touchmove"])window.addEventListener(event,release,{passive:true});
  window.addEventListener("pointerdown",e=>{
    if(e.clientX>=document.documentElement.clientWidth || e.button===1)release();
  },true);
  window.addEventListener("keydown",e=>{
    if(["ArrowDown","ArrowUp","PageDown","PageUp","Home","End","Tab"," "].includes(e.key))release();
  },true);
  window.addEventListener("focusin",e=>{
    if(selectedStep && !e.target.closest("header,.scrolly,.seg"))release();
  });
  function chosen(){
    if(!selectedStep)return null;
    const box=selectedStep.closest(".scrolly").getBoundingClientRect();
    return box.top<innerHeight && box.bottom>0?selectedStep:null;
  }
  const hashId=()=>location.hash.slice(1);
  function params(values){
    const url=new URL(location.href);
    for(const [k,v] of Object.entries(values)) v==null?url.searchParams.delete(k):url.searchParams.set(k,v);
    return url;
  }
  function update(values,hash){
    const url=params(values);
    if(hash)url.hash=hash;
    history.replaceState(hash?{target:hash}:history.state,"",url);
  }
  function focusAt(el){
    if(!el.matches("a,button,input,summary,[tabindex]"))el.tabIndex=-1;
    el.focus({preventScroll:true});
  }
  function restore(id=hashId(),origin=false,focus=true){
    if(!ready||id.startsWith("case/"))return;
    const el=document.getElementById(id||"top");
    document.querySelectorAll(".proof.is-open").forEach(node=>node.classList.remove("is-open"));
    if(el?.matches(".proof"))el.classList.add("is-open");
    if(!el)return;
    const detail=el.closest("details");if(detail)detail.open=true;
    setAway(false);holdHeader(450);
    selectedStep=steps.has(id)?el:null;
    if(steps.has(id)){
      steps.get(id)();
    }else{
      if(id==="gapsLarge"||id==="gapsReg"){
        const m=id==="gapsReg"?"R":"L";
        document.querySelector('#gapSeg button[data-m="'+m+'"]')?.click();
      }
      const target=id==="gapsReg"?document.getElementById("gapsLarge"):el;
      const offset=history.state?.lineTop;
      if(el.matches(".evidenceLink")&&Number.isFinite(offset))
        window.scrollBy({top:el.getBoundingClientRect().top-offset,behavior:"instant"});
      else target.scrollIntoView({behavior:"instant",block:origin?"center":"start"});
    }
    if(focus)focusAt(el.tagName==="DETAILS"?el.querySelector("summary"):el);
  }
  function go(id,source,keep=false){
    if(!ready||!document.getElementById(id))return;
    revision++;
    if(keep){
      const previous=source.closest(".scrolly")?.querySelector(".step.on");
      if(previous)history.replaceState({step:previous.id},"");
    }else if(source?.matches(".evidenceLink")){
      const lineTop=source.getBoundingClientRect().top;
      history.replaceState({backTo:source.id,lineTop},"","#"+source.id);
      history.pushState({target:id,lineTop,from:source.id},"","#"+id);
      restore(id);return;
    }else if(source?.matches(".proofBack")&&history.state?.from===id){
      history.back();return;
    }else if(source?.id)history.replaceState({backTo:source.id},"");
    const state=keep?{step:id}:{target:id};
    if(hashId()===id)history.replaceState(state,"","#"+id);
    else history.pushState(state,"","#"+id);
    restore(id,false,!keep);
    if(keep)source?.focus({preventScroll:true});
  }
  document.addEventListener("click",e=>{
    const link=e.target.closest('a[href^="#"]');
    if(!ready||!link||link.closest("#caseView")||link.hash.startsWith("#case/")||!link.hash||e.defaultPrevented||e.metaKey||e.ctrlKey||e.altKey||e.shiftKey||e.button!==0)return;
    const id=link.hash.slice(1);
    if(!document.getElementById(id))return;
    e.preventDefault();go(id,link);
  });
  window.addEventListener("popstate",e=>{
    revision++;
    if(params({}).searchParams.get("lang")!==lang)update({lang});
    if(hashId().startsWith("case/")||!document.getElementById("caseView").hidden)return;
    if(e.state?.step && steps.has(e.state.step)){
      restore(e.state.step,false,false);
      document.getElementById(e.state.step.replace(/^step-/,"choose-"))?.focus({preventScroll:true});
      return;
    }
    const dest=e.state?.backTo;
    restore(dest||hashId(),!!dest);
  });
  function start(){
    ready=true;
    document.querySelectorAll(".toc a,.s5jump a").forEach((a,i)=>{if(!a.id)a.id="nav6-"+i;});
    const id=hashId(),seq=revision;
    if(!id||id.startsWith("case/"))return;
    const sync=()=>{if(revision===seq && hashId()===id)restore(id,false,false)};
    requestAnimationFrame(sync);
    document.fonts?.ready.then(()=>requestAnimationFrame(sync));
  }
  return {go,update,params,start,chosen,restore,register:(id,fn)=>steps.set(id,fn)};
})();

// Native popovers handle keyboard dismissal, outside clicks and focus return.
for(const note of document.querySelectorAll(".gloss")){
  const position=()=>{
    if(!note.matches(":popover-open"))return;
    const a=document.querySelector('[popovertarget="'+note.id+'"]');
    const box=a.getBoundingClientRect(),w=note.offsetWidth,h=note.offsetHeight;
    note.style.left=Math.max(10,Math.min(innerWidth-w-12,box.left+box.width/2-w/2))+"px";
    note.style.top=Math.max(8,box.bottom+h+18<innerHeight?box.bottom+10:box.top-h-10)+"px";
  };
  note.addEventListener("toggle",position);
  for(const type of ["scroll","resize"])window.addEventListener(type,position,{passive:true});
}
window.addEventListener("pagehide",()=>document.querySelector(".gloss:popover-open")?.hidePopover(),{passive:true});

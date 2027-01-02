/* Site renderer. Runs in two modes:
   - build time (window.__PRERENDER, via build.py): builds the page HTML that gets saved as a real static page;
   - in the browser: pages are already built (body[data-pre]); this only mounts the flipbook and handles the
     Works / Writing filters (#water, #year, #2026 ...). */
const SITE="https://chichenhuang.com";
const params=new URLSearchParams(location.search);
const BD=document.body,R=BD.dataset.r||params.get("r")||"home",SL=BD.dataset.slug||params.get("slug");
const PRE=BD.hasAttribute("data-pre"),M=document.getElementById("main");
const esc=s=>String(s).replace(/&/g,"&amp;").replace(/"/g,"&quot;").replace(/</g,"&lt;");
works.sort((a,b)=>(b.info||"").localeCompare(a.info||""));
texts.sort((a,b)=>(b.iso||b.year||"").localeCompare(a.iso||a.year||""));
const wurl=w=>"/works/"+w.slug+"/",turl=t=>"/writing/"+t.slug+"/";

/* ---------- responsive images ---------- */
const SZ={
 list:"(max-width:700px) calc(100vw - 40px), 560px",
 // listP must equal list: the portrait cover has width:auto, so its layout width comes from sizes
 listP:"(max-width:700px) calc(100vw - 40px), 560px",
 work:"(max-width:700px) calc(100vw - 40px), 1100px",
 t3:"(max-width:700px) 34vw, 360px",
 t4:"(max-width:700px) 26vw, 270px",
 book:"(max-width:980px) calc(50vw - 40px), 450px",
 home:"(max-width:700px) calc(100vw - 40px), 400px",
 ph:"(max-width:700px) calc(100vw - 40px), 320px",
 text:"(max-width:700px) calc(100vw - 40px), 580px",
 thumb:"(max-width:700px) 160px, 220px",
 edhalf:"(max-width:700px) calc(50vw - 28px), 540px"
};
const webp=(s,w,W)=>"/"+s.replace(/\.jpg$/i,w===W?".webp":"-"+w+".webp");
let FIRST=true; // the first "eager" image of a page is the LCP candidate
function pic(src,o={}){
 const m=IM[src];let a=`<img src="/${src}"`;
 if(m){const [W,H,ws]=m;let use=ws;
  if(o.max){use=ws.filter(w=>w<=o.max);const up=ws.find(w=>w>o.max);if(up)use.push(up)}
  if(use.length)a+=` srcset="${use.map(w=>webp(src,w,W)+" "+w+"w").join(", ")}" sizes="${o.sizes||SZ.work}"`;
  a+=` width="${W}" height="${H}"`}
 a+=` alt="${esc(o.alt||"")}"`;
 if(o.hidden)a+=` aria-hidden="true"`;
 if(o.eager){a+=` loading="eager" decoding="async"`;if(FIRST&&!o.low){a+=` fetchpriority="high"`;FIRST=false}else if(o.low)a+=` fetchpriority="low"`}
 else a+=` loading="lazy" decoding="async"`;
 if(o.cls)a+=` class="${o.cls}"`;
 if(o.drag===false)a+=` draggable="false"`;
 if(o.style)a+=` style="${o.style}"`;
 return a+">";
}

/* ---------- flipbook (Animal Guide) ---------- */
let FB=null;
const bookAlt=()=>{const b=works.find(x=>x.book);return b?altOf(b,"pages of the artist's book"):""};
function mountBook(el,pages){
 el.parentNode.querySelectorAll(".fbc").forEach(x=>x.remove());
 const dual=true,N=pages.length;el.innerHTML="";el.className="fb "+(dual?"dual":"single");
 const bar=document.createElement("div");bar.className="fbc";bar.innerHTML=`<button aria-label="Previous page">‹</button><span></span><button aria-label="Next page">›</button>`;el.after(bar);
 const [bp,bn]=bar.querySelectorAll("button"),lab=bar.querySelector("span");
 let k=0,busy=0;
 const agGrid={"2":[[30.37884,50.8935,2.43031],[57.82702,38.31308,4.43174],[62.75911,33.52395,4.43174],[67.69121,28.87777,4.43174]],"3":[[30.59328,48.89207,1.32237],[59.11365,37.02645,3.1451],[64.04575,32.23731,3.1451],[68.90636,27.16226,3.21658]],"4":[[29.23517,50.1787,2.64475],[57.68406,38.52752,4.5747],[62.54467,33.73838,4.64618],[67.54825,29.09221,4.5747]],"5":[[31.95139,45.604,-1.00071],[59.54253,36.66905,2.71623],[64.40315,31.87991,2.78771],[69.4782,27.16226,2.64475]],"6":[[28.16297,47.24803,1.71551],[58.97069,37.16941,3.28806],[63.83131,32.45175,3.35954],[68.83488,27.30522,3.28806]],"7":[[31.52252,49.1065,0.96497],[61.0436,35.16798,1.21515],[65.90422,30.37884,1.28663],[70.83631,25.23231,1.28663]],"8":[[31.95139,42.8163,-2.39457],[59.82845,36.31165,2.43031],[64.68906,31.594,2.50179],[69.69264,26.44746,2.43031]],"9":[[25.94711,46.24732,2.32309],[61.25804,34.88206,1.00071],[66.11866,30.1644,1.07219],[71.05075,25.01787,1.07219]],"10":[[27.23374,44.88921,1.00071],[59.89993,36.24017,2.35883],[64.83202,31.45104,2.35883],[69.69264,26.37598,2.43031]],"11":[[28.87777,44.96069,0.21444],[65.40386,30.80772,-3.1451],[70.26447,26.01858,-3.07362],[75.12509,20.94353,-3.00214]],"12":[[27.87706,44.31737,0.39314],[64.9035,31.2366,-2.64475],[69.76412,26.51894,-2.57327],[74.69621,21.37241,-2.57327]],"13":[[28.94925,43.74553,-0.42888],[66.3331,29.80701,-4.07434],[71.26519,25.01787,-4.07434],[76.1258,20.08578,-4.00286]],"14":[[29.09221,45.10365,0.1787],[64.83202,31.30808,-2.57327],[69.69264,26.59042,-2.50179],[74.62473,21.87277,-2.50179]],"15":[[36.45461,44.67477,-3.71694],[64.11723,32.09435,-1.85847],[68.97784,27.30522,-1.78699],[73.83846,22.23016,-1.71551]],"16":[[25.51823,41.60114,0.21444],[63.40243,32.73767,-1.14367],[68.26305,28.02001,-1.07219],[73.19514,23.30236,-1.07219]],"17":[[29.59257,43.60257,-0.82202],[63.54539,32.59471,-1.28663],[68.406,27.87706,-1.21515],[73.3381,22.73052,-1.21515]],"18":[[31.80843,46.17584,-0.64332],[62.83059,33.30951,-0.57184],[67.76269,28.52037,-0.57184],[72.6233,23.44532,-0.50036]],"19":[[31.02216,42.60186,-2.03717],[63.54539,32.66619,-1.28663],[68.406,27.87706,-1.21515],[73.3381,22.73052,-1.21515]],"20":[[30.45032,42.03002,-2.03717],[62.90207,33.30951,-0.64332],[67.76269,28.52037,-0.57184],[72.76626,23.37384,-0.64332]],"21":[[28.02001,45.38956,0.85776],[64.76054,31.30808,-2.50179],[69.69264,26.51894,-2.50179],[74.55325,21.51537,-2.43031]],"22":[[22.23016,42.03002,2.07291],[64.76054,31.30808,-2.50179],[69.69264,26.59042,-2.50179],[74.55325,21.87277,-2.43031]]};
 const img=(src,i)=>{
  const eager=i<2,o={sizes:SZ.book,eager,drag:false,low:!eager&&false};
  const match=src.match(/(?:^|\/)ag\/p(\d+)\.jpg$/i);
  const parts=match&&agGrid[Number(match[1])];
  if(!parts)return pic(src,{...o,alt:`${bookAlt()}, page ${i+1}`});
  return `<div class="ag-aligned" role="img" aria-label="${bookAlt()}, page ${Number(match[1])-1}">${parts.map(([top,bottom,shift])=>pic(src,{...o,hidden:true,style:`clip-path:inset(${top}% 0 ${bottom}% 0);transform:translateY(${shift}%)`})).join("")}<span class="ag-folio" aria-hidden="true">-${Number(match[1])-1}-</span></div>`;
 };
 let max,els=[],filled=[];
 const bk=document.createElement("div");bk.className="bk";el.appendChild(bk);max=N%2?Math.ceil(N/2)-1:N/2;
 for(let i=0;i<N;i+=2){const l=document.createElement("div");l.className="leaf";l.innerHTML=`<div class="f"></div>${pages[i+1]?`<div class="b"></div>`:""}`;bk.appendChild(l);els.push(l)}
 // pages are only loaded when they are about to be needed (current spread + two ahead)
 function fill(j){if(j<0||j>=els.length||filled[j])return;filled[j]=1;const i=j*2,f=els[j].querySelector(".f"),b=els[j].querySelector(".b");f.innerHTML=img(pages[i],i);if(b)b.innerHTML=img(pages[i+1],i+1)}
 el.__bk=bk;
 function paint(moving){
  fill(k);fill(k+1);fill(k+2);
  els.forEach((e,j)=>{const t=j<k;e.classList.toggle("t",t);e.style.zIndex=(j===moving)?100:(t?j:max-j)});
  el.__bk.style.transform=k===0?"translateX(-25%)":(k===max&&N%2===0?"translateX(25%)":"none");
  bp.disabled=k===0;bn.disabled=k===max;
  lab.textContent=k===0?`1 / ${N}`:(k*2+1<=N?`${k*2} – ${k*2+1} / ${N}`:`${N} / ${N}`);
 }
 function go(d){if(busy)return;const n=k+d;if(n<0||n>max)return;busy=1;const mv=d>0?k:n;k=n;paint(mv);setTimeout(()=>{busy=0;paint(-1)},900)}
 bp.onclick=()=>go(-1);bn.onclick=()=>go(1);
 el.onclick=e=>{const r=el.getBoundingClientRect(),x=(e.clientX-r.left)/r.width;go(x>.5?1:-1)};
 let sx=0,sy=0;el.ontouchstart=e=>{sx=e.touches[0].clientX;sy=e.touches[0].clientY};
 el.ontouchend=e=>{const dx=e.changedTouches[0].clientX-sx,dy=e.changedTouches[0].clientY-sy;if(Math.abs(dx)>40&&Math.abs(dx)>Math.abs(dy)*1.5){e.preventDefault();go(dx<0?1:-1)}};
 paint(-1);FB={el,pages,dual,go};
}
addEventListener("keydown",e=>{if(!FB||!document.body.contains(FB.el))return;if(e.key==="ArrowRight")FB.go(1);else if(e.key==="ArrowLeft")FB.go(-1)});

/* ---------- helpers ---------- */
const zs=t=>t.replace(/([\u3400-\u9fff]+)/g,'<span class="zhs">$1</span>');
const zt=w=>zhOf[w.title]?`<span class="zt">《${zhOf[w.title]}》</span>`:"";
/* alt text = Title (zh) (year) by Chi-Chen Huang (黃琦蓁) — what the photo shows (w.descs[k]); keep in sync with build.py altfor() */
const altOf=(w,d)=>`${w.title}${zhOf[w.title]?" "+zhOf[w.title]:""}${w.info?` (${w.info})`:""} by Chi-Chen Huang (黃琦蓁)${d?` — ${d}`:""}`;
const capOf=(w,k)=>w.caps&&w.caps[k]!==undefined?w.caps[k]:w.full;
const cp=t=>`<p class="cap">${t}</p>`;
const label=w=>w.title+zt(w)+(w.info?", "+w.info:"");
const isYr=v=>/^\d{4}$/.test(v||"");
const years=list=>[...new Set(list.filter(Boolean))].sort().reverse();
const fig=(w,idx)=>{
 const eager=idx<2,src=w.cover||w.imgs[0];
 const st=w.portrait?"aspect-ratio:auto;width:auto;max-width:100%;max-height:520px;margin:0 auto":w.cover?`object-fit:contain;background:${w.coverBg||"#ebf7ed"}`:"";
 return `<a href="${wurl(w)}">${pic(src,{alt:altOf(w,w.cdesc||(w.descs&&w.descs[0])),sizes:w.portrait?SZ.listP:SZ.list,max:1200,eager,style:st})}<div class="capr"><div class="work-caption"><span class="work-title">${zs(w.title)}${zt(w)}</span><span class="work-meta">${[w.info,w.med].filter(Boolean).join(" · ")}</span></div><span class="work-more" aria-hidden="true"><span class="work-chevron">›</span></span></div></a>`};

/* ---------- Works list (filter lives in the #hash) ---------- */
function worksHtml(){
 const n=location.hash.slice(1),yearMode=n==="year"||isYr(n),keep=w=>isYr(n)?w.info===n:(yearMode||!n||n==="all"||n==="series")?true:seriesOf(w)===n;
 const L=(href,t,on)=>`<a href="#${href}"${on?' class="on"':""}>${t}</a>`;
 const seg=`<div class="seg">${L("all","By Series",!yearMode)}${L("year","By Year",yearMode)}</div>`;
 const noF=!n||n==="all"||n==="series";
 const row=yearMode?`<div class="years">${L("year","All",n==="year")}${years([...writingYears,...works.map(w=>w.info)]).map(v=>L(v,v,n===v)).join("")}</div>`:`<div class="years">${L("all","All",noF)}${seriesList2.map(x=>L(x.id,x.label,n===x.id)).join("")}</div>`;
 FIRST=true;let c=0;
 const grid=works.map(w=>keep(w)?fig(w,c++):"").join("");
 return `<h1 class="sr">Works — Chi-Chen Huang 黃琦蓁</h1>${seg}${row}<div class="grid">${grid}</div>${isYr(n)&&!works.some(w=>w.info===n)?'<p class="cap">Coming soon.</p>':""}`;
}
function writingHtml(){
 const n=location.hash.slice(1),L=(href,t,on)=>`<a href="#${href}"${on?' class="on"':""}>${t}</a>`;
 const rows=`<div class="years">${L("all","All",!n||n==="all")}${writingYears.map(v=>L(v,v,n===v)).join("")}</div>`;
 const items=texts.map(t=>(!n||n==="all"||t.year===n)?`<a href="${turl(t)}">${t.thumb?pic(t.thumb.img,{alt:t.thumb.alt,sizes:SZ.thumb,max:400,eager:true}):""}<span class="lt">${t.title}</span>${t.date?`<span class="ld">${t.date}</span>`:""}</a>`:"").join("");
 return `<h1 class="sr">Writing — Chi-Chen Huang 黃琦蓁</h1>${rows}<div class="list">${items||'<p class="cap">Coming soon.</p>'}</div>`;
}

/* ---------- Work page ---------- */
const para=a=>a.map(t=>`<p>${t}</p>`).join("");
function workHtml(w){
 const i=works.indexOf(w),p=works[(i+works.length-1)%works.length],q=works[(i+1)%works.length];
 const pager=`<div class="pager"><a href="${wurl(p)}">← Previous</a><a href="/works/">All works</a><a href="${wurl(q)}">Next →</a></div>`;
 const alt=altOf(w),AD=k=>altOf(w,w.descs&&w.descs[k]),h1=`<h1 class="sr">${w.title}${zhOf[w.title]?" "+zhOf[w.title]:""}${w.info?" ("+w.info+")":""} — Chi-Chen Huang 黃琦蓁</h1>`;
 FIRST=true;
 const big=(k,first)=>pic(w.imgs[k],{alt:AD(k),sizes:SZ.work,eager:first});
 if(w.book){
  // flipbook is mounted by script; the photo below the text is a normal image
  return h1+`<div class="fb" id="fb"></div>${cp(w.full)}<article class="about-work mix"><div lang="en">${para(w.en)}</div></article>${w.photo?`<div class="stack ph">${pic(w.photo,{alt:altOf(w,w.pdesc),sizes:SZ.ph})}</div>${cp(w.full)}`:""}`+pager}
 if(w.slide){
  const t4=w.imgs.length===4;
  return h1+`<div class="thumbs${t4?" t4":""}">${w.imgs.map((x,k)=>pic(x,{alt:AD(k),sizes:t4?SZ.t4:SZ.t3,eager:k<2})).join("")}</div>${cp(w.full)}<article class="about-work"><div lang="en">${para(w.en)}</div></article>`+pager}
 if(w.ed){
  // editorial layout (22 Belongings): wide view + caption once + text, close-up, side-by-side details, closing wide view; photos open in a lightbox
  const Z=w.zoom?"zoom":"",A=AD;let h=h1;
  w.ed.forEach((b,n)=>{
   h+=b.pair?`<div class="edpair">${b.i.map(k=>pic(w.imgs[k],{alt:A(k),sizes:SZ.edhalf,cls:Z})).join("")}</div>`:`<div class="edone">${pic(w.imgs[b.i[0]],{alt:A(b.i[0]),sizes:SZ.work,eager:n===0,cls:Z})}</div>`;
   if(b.cap)h+=cp(b.cap===true?w.full:b.cap);
   if(b.p)h+=`<article class="about-work"><div lang="en">${b.p.map(k=>`<p>${w.en[k]}</p>`).join("")}</div></article>`});
  return `<div class="ed${w.tight?" tight":""}">${h}</div>`+(w.tight?`<article class="about-work"><div lang="en">${para(w.en)}</div></article>`:"")+pager}
 if(w.blocks){
  let h=h1,first=true;
  w.blocks.forEach(b=>{
   h+=b.i.map(k=>{const f=first;first=false;return `<div class="stack">${big(k,f)}</div>${cp(capOf(w,k))}`}).join("");
   if(b.p.length)h+=`<article class="about-work mix"><div lang="en">${b.p.map(k=>`<p>${w.en[k]}</p>`).join("")}</div></article>`;
   if(b.g)h+=`<div class="thumbs t4">${b.g.map(k=>pic(w.imgs[k],{alt:AD(k),sizes:SZ.t4})).join("")}</div>${cp(w.gcap)}`});
  if(w.ack)h+=`<article class="about-work ack"><div lang="en"><h3>${w.ack.h}</h3><p>${w.ack.t}</p></div></article>`;
  return h+pager}
 if(w.mix){
  const cuts=w.mix;let h=h1,first=true;
  const vid=()=>`<div class="stack vb"><video src="/${w.vid}" poster="/${w.poster}" width="${IM[w.poster][0]}" height="${IM[w.poster][1]}" controls playsinline preload="none" aria-label="Video documentation of ${w.title} (${w.info}) by Chi-Chen Huang (黃琦蓁)"></video></div>${cp(w.vcap)}`;
  cuts.forEach((c,j)=>{const end=cuts[j+1]??w.en.length;
   if(!(w.endImg&&j===cuts.length-1)){const f=first;first=false;h+=`<div class="stack">${big(j,f)}</div>${cp(capOf(w,j))}`}
   h+=`<article class="about-work mix"><div lang="en">${para(w.en.slice(c,end))}</div></article>`;
   if(end===w.vidAt&&w.vid)h+=vid()});
  if(w.endImg)h+=`<div class="stack">${big(w.imgs.length-1,false)}</div>${cp(capOf(w,w.imgs.length-1))}`;
  return h+pager}
 return h1+`<div class="stack">${w.imgs.map((x,k)=>big(k,k===0)).join("")}</div>${cp(w.full)}${w.en?`<article class="about-work"><div lang="en">${para(w.en)}</div></article>`:""}`+pager;
}

/* ---------- Text page (Writing) ---------- */
function textHtml(t){
 const ps=t.body.map(x=>`<p>${x}</p>`);let top="";
 (t.figures||[]).forEach((f,n)=>{
  const fig=`<figure class="tfig">${pic(f.img,{alt:f.alt,sizes:SZ.text,eager:f.after<0})}<figcaption class="cap">${f.cap}${f.credit?`　${f.credit}`:""}</figcaption></figure>`;
  if(f.after<0)top+=fig;else ps[f.after]+=fig});   // after:-1 = directly under the title and date; else directly after paragraph #after
 return `<article class="tx" lang="${t.lang||"en"}"><h1>${t.title}</h1>${t.date?`<p class="tmeta">${t.date}</p>`:""}${top}${t.epigraph?`<blockquote class="epi"><p>${t.epigraph.t}</p><p class="by">${t.epigraph.by}</p></blockquote>`:""}${ps.join("")}<div class="pager"><a href="/writing/">← Writing</a></div></article>`;
}
function pageHtml(){
 FIRST=true;
 if(R==="works")return worksHtml();
 if(R==="work"){const w=works.find(x=>x.slug===SL);return w?workHtml(w):"<p>Not found.</p>"}
 if(R==="writing")return writingHtml();
 if(R==="text"){const t=texts.find(x=>x.slug===SL);return t?textHtml(t):"<p>Not found.</p>"}
 if(R==="about")return `<article class="about" lang="en"><h1>About</h1>${about.map(p=>`<p>${p}</p>`).join("")}<div class="contact-box"><h2 class="contact">Education</h2><p class="tight">MFA Candidate, Taipei National University of the Arts</p><p class="tight">BFA, National Taiwan University of Arts</p></div><div class="contact-box second"><h2 class="contact">Contact</h2><p class="tight"><a href="mailto:hello@chichenhuang.com">hello@chichenhuang.com</a></p></div></article>`;
 if(R==="404")return `<article><h1>Page not found</h1><p>This page does not exist. <a href="/">Return to the homepage</a> or see the <a href="/works/">works</a>.</p></article>`;
 return `<h1 class="sr">Chi-Chen Huang 黃琦蓁 — Visual Artist</h1><a class="home" href="/works/"><div class="flip"><div class="in">${pic("img/home.jpg",{cls:"ff",alt:"A person with a backpack walking at night toward a lit stone building",sizes:SZ.home,eager:true})}${pic("img/home2.jpg",{cls:"home-back",alt:"",hidden:true,sizes:SZ.home,eager:true,low:true})}</div></div></a>`;
}

/* ---------- boot ---------- */
if(!PRE)M.innerHTML=pageHtml();
if(R==="works"||R==="writing"){
 const re=()=>{M.innerHTML=R==="works"?worksHtml():writingHtml()};
 if(PRE&&location.hash)re();
 addEventListener("hashchange",re);
}
if(R==="work"&&!window.__PRERENDER){const w=works.find(x=>x.slug===SL);if(w&&w.book)mountBook(document.getElementById("fb"),w.book)}

/* lightbox for photos marked class="zoom" (22 Belongings): click to enlarge, click / Esc to close */
document.addEventListener("click",e=>{
 const im=e.target.closest("img.zoom");if(!im)return;
 const ss=im.getAttribute("srcset"),big=ss?ss.split(",").map(s=>s.trim().split(" ")[0]).pop():im.src;
 const o=document.createElement("div");o.className="lb";o.setAttribute("role","dialog");o.setAttribute("aria-label","Enlarged image");o.tabIndex=-1;
 o.innerHTML=`<img src="${big}" alt="${esc(im.alt)}">`;
 const close=()=>{o.remove();document.removeEventListener("keydown",k);document.body.style.overflow=""},k=ev=>{if(ev.key==="Escape")close()};
 o.onclick=close;document.addEventListener("keydown",k);document.body.style.overflow="hidden";document.body.appendChild(o);o.focus();
});

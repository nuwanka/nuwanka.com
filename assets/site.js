(()=>{
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const fine=matchMedia('(hover:hover) and (pointer:fine)').matches;
const reduce=matchMedia('(prefers-reduced-motion:reduce)').matches;
const lerp=(a,b,t)=>a+(b-a)*t;
let vw=innerWidth,vh=innerHeight;addEventListener('resize',()=>{vw=innerWidth;vh=innerHeight});

/* ---------- curtain / page transitions ---------- */
const cur=$('.curtain');
function lift(){if(!cur)return;cur.classList.add('show');setTimeout(()=>cur.classList.add('up'),sessionStorage.nk?260:900);sessionStorage.nk=1;setTimeout(()=>document.body.classList.add('ready'),400)}
addEventListener('pageshow',e=>{if(e.persisted&&cur){cur.classList.add('up')}});
document.readyState==='complete'?lift():addEventListener('load',lift);
document.addEventListener('click',e=>{
  const a=e.target.closest('a');if(!a||!cur)return;
  const href=a.getAttribute('href')||'';
  if(a.target==='_blank'||e.metaKey||e.ctrlKey||e.shiftKey||href.startsWith('#')||href.startsWith('mailto:')||/^https?:/.test(href)||!/\.html(#.*)?$/.test(href))return;
  e.preventDefault();closeMenu();
  cur.classList.remove('up');cur.classList.add('down');void cur.offsetWidth;cur.classList.remove('down');
  setTimeout(()=>{location.href=href},reduce?0:950);
});

/* ---------- menu ---------- */
const menu=$('.menu');
function openMenu(){if(!menu)return;menu.classList.add('open');document.documentElement.style.overflow='hidden';menu.setAttribute('aria-hidden','false');setTimeout(()=>$('nav a',menu)?.focus({preventScroll:true}),400)}
function closeMenu(){if(!menu)return;menu.classList.remove('open');document.documentElement.style.overflow='';menu.setAttribute('aria-hidden','true')}
$$('[data-menu]').forEach(b=>b.addEventListener('click',openMenu));
$$('[data-close]').forEach(b=>b.addEventListener('click',closeMenu));
addEventListener('keydown',e=>{if(e.key==='Escape')closeMenu()});
if(menu){const imgs=$$('.peek img',menu);$$('nav a',menu).forEach((a,i)=>a.addEventListener('mouseenter',()=>imgs.forEach((im,j)=>im.classList.toggle('on',j===i))));imgs[0]?.classList.add('on')}

/* ---------- Muscat clock ---------- */
function clock(){const t=new Date().toLocaleTimeString('en-GB',{timeZone:'Asia/Muscat',hour:'2-digit',minute:'2-digit'});$$('[data-clock]').forEach(n=>n.textContent=t)}clock();setInterval(clock,20000);

/* ---------- cursor ---------- */
if(fine&&!reduce){
  const c=document.createElement('div');c.className='cur';c.innerHTML='<div class="r"></div><div class="d"></div><div class="lbl"></div>';document.body.appendChild(c);document.body.classList.add('has-cur');
  const r=$('.r',c),d=$('.d',c),l=$('.lbl',c);let mx=vw/2,my=vh/2,rx=mx,ry=my;
  addEventListener('mousemove',e=>{mx=e.clientX;my=e.clientY});
  document.addEventListener('mouseover',e=>{const v=e.target.closest('[data-cursor]');const h=e.target.closest('a,button,input,select,textarea,label,[data-tilt]');c.classList.toggle('view',!!v);l.textContent=v?v.dataset.cursor:'';c.classList.toggle('hov',!!h&&!v)});
  (function loop(){rx=lerp(rx,mx,.16);ry=lerp(ry,my,.16);d.style.transform=`translate(${mx}px,${my}px)`;r.style.transform=`translate(${rx}px,${ry}px)`;l.style.left=rx+'px';l.style.top=ry+'px';requestAnimationFrame(loop)})();
}

/* ---------- reveals ---------- */
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}}),{rootMargin:'0px 0px -8% 0px',threshold:.08});
$$('[data-reveal],.frame,[data-lines],.line').forEach(n=>io.observe(n));

/* ---------- counters ---------- */
const cio=new IntersectionObserver(es=>es.forEach(e=>{if(!e.isIntersecting)return;cio.unobserve(e.target);const n=e.target,to=+n.dataset.count,pre=n.dataset.pre||'',suf=n.dataset.suf||'';const t0=performance.now(),D=reduce?1:1800;(function f(t){const k=Math.min(1,(t-t0)/D),v=Math.round(to*(1-Math.pow(1-k,4)));n.textContent=pre+v+suf;if(k<1)requestAnimationFrame(f)})(t0)}),{threshold:.4});
$$('[data-count]').forEach(n=>cio.observe(n));

/* ---------- word colour reveal ---------- */
$$('[data-words]').forEach(p=>{p.innerHTML=p.textContent.trim().split(/\s+/).map(w=>'<span class="w">'+w+'</span>').join(' ')});

/* ---------- mouse parallax target ---------- */
let px=0,py=0,tx=0,ty=0;addEventListener('mousemove',e=>{tx=e.clientX/vw-.5;ty=e.clientY/vh-.5});

/* ---------- header theme + hide ---------- */
const hdr=$('.hdr');let lastY=scrollY;
const themed=$$('[data-theme]');

/* ---------- horizontal scroll ---------- */
const hs=$$('.hscroll');

/* ---------- main loop ---------- */
const driftEls=$$('[data-drift]'),heroEl=$('.hero');
const speedEls=$$('[data-speed]'),mouseEls=$$('[data-mouse]'),wordsEls=$$('[data-words]');
function frame(){
  const y=scrollY;
  px=lerp(px,tx,.06);py=lerp(py,ty,.06);
  if(!reduce){
    for(const el of speedEls){const r=el.parentElement.getBoundingClientRect();if(r.bottom<-200||r.top>vh+200)continue;const off=(r.top+r.height/2-vh/2);el.style.transform=`translate3d(0,${(-off*+el.dataset.speed).toFixed(1)}px,0)${el.dataset.scale?` scale(${el.dataset.scale})`:''}`}
    for(const el of mouseEls){const m=+el.dataset.mouse;el.style.translate=`${(px*m).toFixed(1)}px ${(py*m*.6).toFixed(1)}px`}
  }
  if(heroEl&&driftEls.length){const hh=heroEl.offsetHeight;const k=Math.min(1,Math.max(0,y/(hh*.75)));const e=k*k*(3-2*k);
    for(const el of driftEls){const d=+el.dataset.drift;el.style.transform=`translate3d(${(d*e*38).toFixed(2)}vw,${(e*-4).toFixed(2)}vh,0) rotate(${(d*e*3).toFixed(2)}deg)`;el.style.opacity=(1-e*1.15).toFixed(3)}}
  for(const p of wordsEls){const r=p.getBoundingClientRect();const k=Math.min(1,Math.max(0,(vh*.85-r.top)/(r.height+vh*.35)));const ws=p.children,n=ws.length,lit=Math.floor(k*n*1.05);for(let i=0;i<n;i++)ws[i].classList.toggle('lit',i<lit)}
  for(const s of hs){const tr=$('.track',s);if(!tr)continue;const r=s.getBoundingClientRect();const max=tr.scrollWidth-vw;const k=Math.min(1,Math.max(0,-r.top/(r.height-vh)));tr.style.transform=`translate3d(${(-max*k).toFixed(1)}px,0,0)`;const bar=$('.hbar i',s);if(bar)bar.style.transform=`scaleX(${k})`}
  if(hdr){
    let light=false;for(const t of themed){const r=t.getBoundingClientRect();if(r.top<=46&&r.bottom>=46){light=t.dataset.theme==='light';break}}
    hdr.classList.toggle('light',light);
    if(!menu?.classList.contains('open')){if(y>lastY+6&&y>240)hdr.classList.add('hide');else if(y<lastY-6||y<240)hdr.classList.remove('hide')}
    lastY=y;
  }
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);

/* ---------- magnetic ---------- */
if(fine&&!reduce)$$('.mag').forEach(b=>{b.addEventListener('mousemove',e=>{const r=b.getBoundingClientRect();b.style.transform=`translate(${(e.clientX-r.left-r.width/2)*.25}px,${(e.clientY-r.top-r.height/2)*.35}px)`});b.addEventListener('mouseleave',()=>{b.style.transform=''})});

/* ---------- tilt ---------- */
if(fine&&!reduce)$$('[data-tilt]').forEach(c=>{const k=+c.dataset.tilt||8;c.addEventListener('mousemove',e=>{const r=c.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;c.style.transform=`perspective(1100px) rotateY(${x*k}deg) rotateX(${-y*k}deg)`;c.style.setProperty('--gx',(x+.5)*100+'%');c.style.setProperty('--gy',(y+.5)*100+'%')});c.addEventListener('mouseleave',()=>{c.style.transform=''})});

/* ---------- follow image on chapter rows ---------- */
const fl=$('.float');
if(fl&&fine){const im=$('img',fl);let fx=0,fy=0,gx=0,gy=0,on=false;
  $$('.chapters [data-img]').forEach(row=>{row.addEventListener('mouseenter',()=>{im.src=row.dataset.img;fl.classList.add('on');on=true});row.addEventListener('mouseleave',()=>{fl.classList.remove('on');on=false})});
  addEventListener('mousemove',e=>{gx=e.clientX;gy=e.clientY});
  (function f(){fx=lerp(fx,gx,.12);fy=lerp(fy,gy,.12);fl.style.transform=`translate(${fx}px,${fy}px) rotate(${(gx-fx)*.04}deg)`;requestAnimationFrame(f)})();}

/* ---------- accordions ---------- */
$$('.acc button').forEach(b=>b.addEventListener('click',()=>{const it=b.closest('.acc-i');const open=it.classList.toggle('open');b.setAttribute('aria-expanded',open)}));

/* ---------- flip cards ---------- */
$$('[data-flip]').forEach(c=>{c.addEventListener('click',()=>c.classList.toggle('flipped'));c.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();c.classList.toggle('flipped')}})});

/* ---------- tabs (network) ---------- */
$$('[data-net]').forEach(b=>b.addEventListener('click',()=>{$$('[data-net]').forEach(x=>x.classList.toggle('on',x===b));$$('[data-net-panel]').forEach(p=>p.classList.toggle('on',p.dataset.netPanel===b.dataset.net));window.__net&&window.__net(b.dataset.net)}));

/* ---------- forms ---------- */
const FORM_ENDPOINT='https://api.web3forms.com/submit';
const FORM_KEY= '13b156b5-d19c-4f11-b22a-c4b7b0554a44';
$$('form[data-form]').forEach(f=>{
  const st=$('.status',f),btn=$('button[type=submit]',f);
  $$('.chips button',f).forEach(ch=>ch.addEventListener('click',()=>{$$('.chips button',f).forEach(x=>x.setAttribute('aria-pressed',x===ch));const t=$('[name=topic]',f);if(t)t.value=ch.dataset.v||ch.textContent}));
  f.addEventListener('submit',async e=>{
    e.preventDefault();const fd=new FormData(f);
    if(fd.get('_honey'))return;
    if(!fd.get('name')||!fd.get('email')||!f.email.checkValidity()){st.textContent='Please add your name and a valid email.';st.className='status err';return}
    if(FORM_KEY.includes('WEB3FORMS')){st.textContent='This is a preview, so nothing was sent. On the live site your message goes straight to Nuwanka.';st.className='status ok';return}
    btn.disabled=true;st.textContent='Sending…';st.className='status';
    try{const o=Object.fromEntries(fd);delete o._honey;o.access_key=FORM_KEY;o.subject='nuwanka.com: '+(o.topic||'Message')+' from '+o.name;o.from_name='nuwanka.com';o.replyto=o.email;o.botcheck='';
      const r=await fetch(FORM_ENDPOINT,{method:'POST',headers:{'Content-Type':'application/json',Accept:'application/json'},body:JSON.stringify(o)});
      const j=await r.json().catch(()=>({}));if(!r.ok||j.success===false)throw 0;f.reset();st.textContent='Thank you. Your message is on its way, and Nuwanka will reply personally.';st.className='status ok'}
    catch(_){st.textContent='Something went wrong. Please try again in a moment.';st.className='status err'}
    finally{btn.disabled=false}
  });
});

/* ---------- book drawer ---------- */
const dr=$('.drawer');
if(dr){const t=$('[data-book-title]',dr),p=$('[data-book-price]',dr),top=$('[name=topic]',dr),msg=$('[name=message]',dr);
  $$('[data-order]').forEach(b=>b.addEventListener('click',()=>{t.textContent=b.dataset.order;p.textContent=b.dataset.price;top.value='Order: '+b.dataset.order+' ('+b.dataset.price+')';msg.value='I would like to order '+b.dataset.order+'. Please send me the invoice.';dr.classList.add('open');document.documentElement.style.overflow='hidden';setTimeout(()=>$('[name=name]',dr).focus({preventScroll:true}),500)}));
  $$('[data-drawer-close]',dr).forEach(b=>b.addEventListener('click',()=>{dr.classList.remove('open');document.documentElement.style.overflow=''}));
  addEventListener('keydown',e=>{if(e.key==='Escape'){dr.classList.remove('open');document.documentElement.style.overflow=''}});
}

/* ---------- network constellation ---------- */
const cv=$('#constellation');
if(cv){
  const ctx=cv.getContext('2d');const cols={investors:'#E2231A',holders:'#4a6cf0',services:'#FFC20E'};const keys=Object.keys(cols);
  let W,H,DPR=Math.min(2,devicePixelRatio||1),nodes=[],focus=null,mx=-1e3,my=-1e3;
  function size(){const r=cv.getBoundingClientRect();W=r.width;H=r.height;cv.width=W*DPR;cv.height=H*DPR;ctx.setTransform(DPR,0,0,DPR,0,0);
    const n=Math.round(Math.min(110,W*H/9000));nodes=Array.from({length:n},(_,i)=>({x:Math.random()*W,y:Math.random()*H,vx:(Math.random()-.5)*.25,vy:(Math.random()-.5)*.25,k:keys[i%3],r:1.6+Math.random()*2.4}));
    nodes.push({x:W/2,y:H/2,vx:0,vy:0,k:'you',r:7,fixed:1})}
  size();addEventListener('resize',size);
  cv.addEventListener('mousemove',e=>{const r=cv.getBoundingClientRect();mx=e.clientX-r.left;my=e.clientY-r.top});cv.addEventListener('mouseleave',()=>{mx=my=-1e3});
  window.__net=k=>{focus=k};
  let vis=true;new IntersectionObserver(([e])=>{vis=e.isIntersecting}).observe(cv);
  (function tick(){requestAnimationFrame(tick);if(!vis)return;ctx.clearRect(0,0,W,H);const c=nodes[nodes.length-1];
    for(const n of nodes){if(n.fixed)continue;if(!reduce){n.x+=n.vx;n.y+=n.vy}const dx=mx-n.x,dy=my-n.y,d=Math.hypot(dx,dy);if(d<140){n.x+=dx*.012;n.y+=dy*.012}if(n.x<0||n.x>W)n.vx*=-1;if(n.y<0||n.y>H)n.vy*=-1}
    for(let i=0;i<nodes.length;i++){const a=nodes[i];for(let j=i+1;j<nodes.length;j++){const b=nodes[j];const d=Math.hypot(a.x-b.x,a.y-b.y);const lim=(a.k==='you'||b.k==='you')?230:120;if(d<lim){const hot=focus&&(a.k===focus||b.k===focus);ctx.strokeStyle=hot?`rgba(216,182,119,${(1-d/lim)*.75})`:`rgba(246,241,232,${(1-d/lim)*(focus?.08:.22)})`;ctx.lineWidth=(a.k==='you'||b.k==='you')?1:.6;ctx.beginPath();ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y);ctx.stroke()}}}
    for(const n of nodes){const dim=focus&&n.k!==focus&&n.k!=='you';ctx.globalAlpha=dim?.22:1;ctx.fillStyle=n.k==='you'?'#f6f1e8':cols[n.k];ctx.beginPath();ctx.arc(n.x,n.y,n.r*(focus===n.k?1.5:1),0,7);ctx.fill();if(n.k==='you'){ctx.strokeStyle='rgba(216,182,119,.6)';ctx.beginPath();ctx.arc(n.x,n.y,16+Math.sin(performance.now()/500)*3,0,7);ctx.stroke()}}
    ctx.globalAlpha=1;
  })();
}

/* ---------- Kottech emblem interaction ---------- */
$$('[data-force]').forEach(el=>{const k=el.dataset.force;el.addEventListener('mouseenter',()=>document.body.dataset.force=k);el.addEventListener('mouseleave',()=>delete document.body.dataset.force);el.addEventListener('focus',()=>document.body.dataset.force=k);el.addEventListener('blur',()=>delete document.body.dataset.force)});

/* fit the hero name onto one line */
(function(){const h=$('.hero .l-title h1');if(!h)return;
  function fit(){h.style.fontSize='100px';const w=h.getBoundingClientRect().width||1;const target=Math.min(vw*(vw<700?.9:.8),1400);h.style.fontSize=Math.min(150,100*target/w).toFixed(2)+'px'}
  window.__fitName=fit;fit();addEventListener('resize',fit);document.fonts&&document.fonts.ready.then(fit)})();
document.documentElement.classList.add('js');
})();

// SPDX-License-Identifier: AGPL-3.0-only
// © 2026 Alvin Richards
(async()=>{
const {THREE,OrbitControls}=T3, $=q=>document.getElementById(q), Q=new URLSearchParams(location.search);
if(Q.has('embed')) document.body.className='embed';
let zip;
if($('blob')){ $('model').hidden=true; zip=new Blob([Uint8Array.from(atob($('blob').textContent),c=>c.charCodeAt(0))]); }
else { const m=Q.get('m')||'overview'; $('model').value=m; $('model').onchange=e=>location.search='?m='+e.target.value; if(!/^[a-z0-9-]+$/.test(m)) throw Error('no model named'); const r=await fetch(m+'.bin',{cache:'no-cache'}); if(!r.ok) throw Error(m+'.bin: HTTP '+r.status); zip=await r.blob(); }
const raw=await new Response(zip.stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
const hl=new DataView(raw).getUint32(0,true), H=JSON.parse(new TextDecoder().decode(new Uint8Array(raw,4,hl)));
const V=new Float32Array(raw,4+hl,H.nv*3), I=new Uint32Array(raw,4+hl+H.nv*12);
document.title=$('title').textContent=H.title; $('title').onclick=()=>$('ui').classList.toggle('min'); if(innerWidth<640)$('ui').classList.add('min');
const R=new THREE.WebGLRenderer({antialias:true}); R.setPixelRatio(Math.min(devicePixelRatio,2)); R.localClippingEnabled=true; document.body.prepend(R.domElement);
const S=new THREE.Scene(); S.background=new THREE.Color('#eef1f4');
const cam=new THREE.PerspectiveCamera(40,1,20,40000); cam.up.set(0,0,1);
const ctl=new OrbitControls(cam,R.domElement);
S.add(new THREE.HemisphereLight('#ffffff','#9aa3ad',2.2)); const sun=new THREE.DirectionalLight('#ffffff',1.8); sun.position.set(-2000,6000,5000); S.add(sun);
const clip=new THREE.Plane(new THREE.Vector3(-1,0,0),1e6), mats={}, meshes=[], on={};
const line=new THREE.LineBasicMaterial({color:'#2a2a2a',transparent:true,opacity:.45,clippingPlanes:[clip]});
const mat4=T=>new THREE.Matrix4().set(...T[0],...T[1],...T[2],0,0,0,1);

// assembly tree; positions, turns and visibility come from the generator's own Dynamic Component formulas
let q=0; const labs=[], st={}; for(const m of H.motions) st[m.key]=m.stops[0];
const SIN=a=>Math.sin(a*Math.PI/180), COS=a=>Math.cos(a*Math.PI/180), ABS=Math.abs, calc={};
const fn=e=>new Function('at','SIN','COS','ABS','return '+e), at=k=>k in calc?calc[k](at,SIN,COS,ABS):(st[k]??0); for(const k in H.calc||{})calc[k]=fn(H.calc[k]);
const run1=f=>f(at,SIN,COS,ABS), MV=['x','y','z','rotx','roty','rotz'];
const nodes=H.nodes.map(n=>{const g=new THREE.Group(); g.matrixAutoUpdate=false; const body=new THREE.Group(); body.matrixAutoUpdate=false; body.matrix.copy(mat4(n.shift)); g.add(body);
 const mv=MV.filter(k=>n[k]).map(k=>[k,fn(n[k])]); return {g,body,T:mat4(n.T),mv,hid:n.hidden&&fn(n.hidden)}});
for(const l of Object.values(H.steps||{}))for(const p of l)if(p.node!=null)Object.assign(nodes[p.node],{hid:null,fade:p.fit?0:1,lift:0,mats:[]});   // these parts follow their step, not a switch at half travel
H.nodes.forEach((n,k)=>(n.parent===null?S:nodes[n.parent].g).add(nodes[k].g));
const place=n=>{n.g.matrix.copy(n.T); if(!n.mv.length)return; const o=new THREE.Vector3().setFromMatrixPosition(n.T); let rot=null;
 for(const [k,f] of n.mv){const v=run1(f); if(k.length===1)o[k]=v; else rot=new THREE.Matrix4()['makeRotation'+k[3].toUpperCase()](v*Math.PI/180)}
 if(rot)n.g.matrix.copy(rot); n.g.matrix.setPosition(o)};
const pose=()=>{for(const n of nodes){place(n); n.g.visible=!(n.hid&&run1(n.hid)); if(n.mats){n.g.matrix.multiply(new THREE.Matrix4().makeTranslation(0,0,n.lift)); n.g.visible=n.fade>0; for(const [m,o] of n.mats)m.opacity=o*n.fade}} draw()};

// parts that move, look and switch together are drawn as one mesh; `first` finds the part under a triangle
const groups={}, edges={};
for(const p of H.parts){const k=[p[3],p[4],p[5],p[2].join('|')].join('/'); (groups[k]??=[]).push(p); for(const t of p[2])on[t]=true; if(!p[2].length)on['']=true}
const geo=list=>{let nv=0,ni=0; for(const p of list){nv+=p[7];ni+=p[9]} const v=new Float32Array(nv*3), ix=new Uint32Array(ni), first=[]; let a=0,b=0;
 for(const p of list){first.push(b/3); v.set(V.subarray(p[6]*3,(p[6]+p[7])*3),a*3); for(let i=0;i<p[9];i++)ix[b+i]=I[p[8]+i]+a; a+=p[7]; b+=p[9]}
 const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.BufferAttribute(v,3)); g.setIndex(new THREE.BufferAttribute(ix,1)); return [g,first]};
const lines=list=>{const got=list.map(p=>edges[p[6]]??=new THREE.EdgesGeometry(geo([p])[0],28).attributes.position.array); let n=0; for(const e of got)n+=e.length;
 const v=new Float32Array(n); n=0; for(const e of got){v.set(e,n);n+=e.length} return new THREE.BufferGeometry().setAttribute('position',new THREE.BufferAttribute(v,3))};
for(const list of Object.values(groups)){
 const [,,tags,node,rgb,al]=list[0], [g,first]=geo(list), fades=nodes[node].mats, key=rgb+'/'+al+(fades?'/'+node:''), made=!mats[key];
 const m=mats[key]??=new THREE.MeshLambertMaterial({color:new THREE.Color().setRGB(...rgb.map(c=>c/255),THREE.SRGBColorSpace),transparent:al<1||!!fades,opacity:al,depthWrite:al>=1,side:THREE.DoubleSide,flatShading:true,clippingPlanes:[clip],polygonOffset:al<1,polygonOffsetFactor:1,polygonOffsetUnits:64});
 if(fades&&made)fades.push([m,al]);
 const o=new THREE.Mesh(g,m); o.userData={tags,node,al,list,first}; nodes[node].body.add(o); meshes.push(o);
 if(al>=1) o.add(new THREE.LineSegments(lines(list),fades?(nodes[node].line??=(()=>{const l=line.clone(); l.clippingPlanes=[clip]; fades.push([l,line.opacity]); return l})()):line));
}
for(const [x,y,z,dx,dy,dz,text,tag] of H.labels){ on[tag]=true; const e=document.createElement('div'); e.className='lab'; e.textContent=text; document.body.append(e); labs.push({a:new THREE.Vector3(x,y,z),b:new THREE.Vector3(x+dx,y+dy,z+dz),e,tag,text});}
const boxes={}; for(const t of Object.keys(on).filter(t=>t).sort()){const l=document.createElement('label'), c=document.createElement('input'); c.type='checkbox'; c.onchange=()=>{on[t]=c.checked;tagsOn()}; l.append(c,' '+t); $('tags').append(l); boxes[t]=c;}
const tagsOn=()=>{on['']=true; for(const m of meshes)m.visible=m.userData.tags.every(t=>on[t]); for(const g of go)g[7].hidden=!g[8].some(m=>m.visible); draw()};
const go=[];
const seen=o=>{for(;o;o=o.parent)if(!o.visible)return false; return true};
// keep the scene's viewing direction (and a close-up's own distance), and set the distance so what it frames fills the window beside the panel
const frame=s=>{S.updateMatrixWorld(true); const pick=s.focus?m=>m.userData.tags.some(t=>s.focus.includes(t)):!s.fit||s.fit==='all'?m=>m.visible:m=>m.userData.list.some(p=>s.fit.includes(p[12]));
 const own=meshes.filter(pick).map(m=>new THREE.Box3().setFromObject(m)), b=new THREE.Box3(); if(!own.length)return; for(const o of own)b.union(o);
 const u=$('ui').getBoundingClientRect(), pad=u.height>innerHeight*.4&&u.right<innerWidth*.4?u.right:0, c=b.getCenter(new THREE.Vector3()), tv=Math.tan(cam.fov*Math.PI/360), th=tv*(innerWidth-pad)/innerHeight;
 const d=cam.position.clone().sub(ctl.target).normalize(), r=new THREE.Vector3(0,0,1).cross(d).normalize(), up=d.clone().cross(r); let far=0;
 for(const o of own)for(let k=0;k<8;k++){const p=new THREE.Vector3(k&1?o.max.x:o.min.x,k&2?o.max.y:o.min.y,k&4?o.max.z:o.min.z).sub(c); far=Math.max(far,Math.abs(p.dot(r))/th+p.dot(d),Math.abs(p.dot(up))/tv+p.dot(d))}
 far/=s.zoom||.9; if(!s.focus&&!s.fit&&cam.position.distanceTo(ctl.target)<.7*far)return; c.addScaledVector(r,-pad*far*tv/innerHeight); ctl.target.copy(c); cam.position.copy(c).addScaledVector(d,far)};
// a parallel projection is the same camera moved far back with a narrow lens
const show=n=>{const s=H.scenes[n]; for(const t in boxes)on[t]=boxes[t].checked=s.on.includes(t); const e=new THREE.Vector3(...(s.eye||H.eye)),a=new THREE.Vector3(...(s.at||H.at)); cam.fov=s.flat?2:s.fov||40; cam.near=s.flat?20000:20; cam.far=s.flat?900000:60000;
 if(Math.hypot(e.x-a.x,e.y-a.y)<1)e.y-=1; cam.position.copy(e); ctl.target.copy(a); tagsOn(); frame(s); cam.updateProjectionMatrix(); ctl.update(); draw()};
for(const n in H.scenes)$('scene').add(new Option(n)); $('scene').onchange=e=>show(e.target.value);

// motion: a button steps through the ANIMATE stops, the slider holds any position between them
const uses=(f,key,been=new Set())=>[...(f||'').matchAll(/at\("([^"]+)"\)/g)].some(([,k])=>k===key||!been.has(k)&&been.add(k)&&uses(H.calc[k],key,been));
const locks=()=>{for(const [key,on,need,why] of H.locks||[]){const a=go.find(g=>g[0].key===key), b=go.find(g=>g[0].key===on); if(!a||!b)continue;
  const no=b[5]()!==need; a[1].disabled=a[3].disabled=no; a[6].textContent=no?why:''}};
for(const m of H.motions){const h=document.createElement('h2'), b=document.createElement('button'), r=document.createElement('input'); h.textContent=m.label; const keyed=H.nodes.map((n,k)=>MV.concat('hidden').some(a=>uses(n[a],m.key))?k:-1).filter(k=>k>=0), build=m.stops.length>2&&H.nodes.some(n=>uses(n.hidden,m.key)); b.textContent=build?'Next step':'Animate';
 Object.assign(r,{type:'range',min:Math.min(...m.stops),max:Math.max(...m.stops),step:.005,value:m.stops[0]}); r.setAttribute('aria-label',m.label);
 const steps=H.steps?.[m.key], say=steps&&document.createElement('div'), total=steps&&steps.reduce((a,p)=>a+p.sec,0);
 // stepped motion: the slider runs over the whole sequence, and the panel turns only inside its own step
 let back=false, home=null; const staged=v=>{let t=v*total, now=-1; steps.forEach((p,k)=>{const x=Math.min(1,Math.max(0,t/p.sec)), n=nodes[p.node]; t-=p.sec; if(x>0&&x<1)now=k;
   if(p.turn){const o=go.find(g=>g[0].key===p.turn); if(!o)return; if(v>0&&home===null){home=st[p.turn];o[4]()} if(home!==null)st[p.turn]=o[3].value=home+(p.to-home)*x*x*(3-2*x); if(v<=0)home=null;
     o[1].disabled=o[3].disabled=v>0; o[1].textContent=v>0?'Locked':'Animate'}
   else if(p.swing){st[m.key]=m.stops[0]+(m.stops.at(-1)-m.stops[0])*x*x*(3-2*x); n.fade=x>0?0:1}
   else if(p.fit)n.fade=x; else{n.lift=p.lift*Math.min(1,x/.6); n.fade=1-Math.max(0,x-.6)/.4; if(x>=1)n.fade=0}});
  say.textContent=v<=0?'Deployed':v>=1?'Transport':now<0?'':back?`Step ${steps.length-now} of ${steps.length}: ${steps[now].back}`:`Step ${now+1} of ${steps.length}: ${steps[now].text}`};
 const box=document.createElement('div'), say2=document.createElement('div'); say2.className='say';
 let i=0,run=0,at=m.stops[0]; const set=v=>{if(v!==at)back=v<at; at=v; if(steps)staged(v); else st[m.key]=v; if(build)i=m.stops.filter(q=>q<=v+1e-6).length-1,say2.textContent=`Step ${m.stops.filter(q=>q<=v+1e-6).length} of ${m.stops.length}`; r.value=v; locks(); pose()}; r.oninput=()=>{run++;set(+r.value)};
 b.onclick=()=>{i=(i+1)%m.stops.length; if(m.stops[i]===at)i=(i+1)%m.stops.length; const a=at,z=m.stops[i],ms=steps?total*1000*Math.abs(z-a):1200,id=++run; if(matchMedia('(prefers-reduced-motion: reduce)').matches)return set(z); const t0=performance.now(); const f=t=>{if(id!==run)return; const k=Math.min(1,(t-t0)/ms); set(a+(z-a)*(steps?k:k*k*(3-2*k))); if(k<1)requestAnimationFrame(f)}; requestAnimationFrame(f)};
 box.append(h,b,r); $('motions').append(box); if(steps){say.className='say';box.append(say);staged(at)} if(build){box.append(say2);set(at)} const why=document.createElement('div'); why.className='why'; box.append(why);
 const under=k=>{for(;k!==null&&k!==undefined;k=H.nodes[k].parent)if(k===m.node||keyed.includes(k))return true}; go.push([m,b,set,r,()=>run++,()=>at,why,box,meshes.filter(o=>under(o.userData.node)),build]);}
locks();
const nodeUp=k=>{while(k!==null&&k!==undefined){const g=go.find(g=>g[0].node===k||MV.concat('hidden').some(a=>H.nodes[k][a]?.includes('"'+g[0].key+'"'))); if(g)return g; k=H.nodes[k].parent}};

const lim=new THREE.Box3(); pose(); S.updateMatrixWorld(true); lim.setFromObject(S);
const cut=()=>{const a=$('axis').value; if(a===''){clip.constant=1e6;$('cutv').textContent=''}else{const l=lim.min.getComponent(+a),h=lim.max.getComponent(+a),v=l+(h-l)*$('cut').value/1000; clip.normal.set(0,0,0).setComponent(+a,-1); clip.constant=v; $('cutv').textContent='at '+Math.round(v)+'mm'}draw()};
$('axis').onchange=$('cut').oninput=cut;
// labels: each goes to the free spot nearest to where the model puts it, with its leader redrawn to that spot
const ink=$('leaders').getContext('2d'), STEP=[]; for(let y=0;y<=44;y++)for(const x of [0,.6,-.6,1.2,-1.2])STEP.push([x,y],[x,-y]); STEP.sort((p,q)=>Math.hypot(p[0]*9,p[1])-Math.hypot(q[0]*9,q[1]));
const labels=()=>{const w=innerWidth,h=innerHeight,put=[],said=new Set(); ink.canvas.width=w; ink.canvas.height=h; ink.strokeStyle=ink.fillStyle='#1a1a1a'; ink.lineWidth=1;
 for(const l of labs){const p=l.b.clone().project(cam), show=on[l.tag]&&p.z<1&&!said.has(l.text); l.e.style.display=show?'':'none'; if(show){said.add(l.text); put.push({l,x:(p.x+1)*w/2,y:(1-p.y)*h/2})}}
 for(const p of put){p.w=p.l.e.offsetWidth; p.h=p.l.e.offsetHeight} put.sort((a,b)=>a.y-b.y);
 const done=['ui','credit'].map(q=>$(q).getBoundingClientRect()).map(u=>({x:(u.left+u.right)/2,y:(u.top+u.bottom)/2,w:u.width,h:u.height}));
 for(const p of put){const X=p.x,Y=p.y; for(const [i,j] of STEP){p.x=Math.max(p.w/2+4,Math.min(w-p.w/2-4,X+i*p.w)); p.y=Y+j*9; if(p.y<p.h/2+2||p.y>h-p.h/2-2)continue;
   if(done.every(q=>Math.abs(p.x-q.x)>=(p.w+q.w)/2+4||Math.abs(p.y-q.y)>=(p.h+q.h)/2+3))break}
  done.push(p); p.l.e.style.transform=`translate(${p.x}px,${p.y}px) translate(-50%,-50%)`; const a=p.l.a.clone().project(cam), ax=(a.x+1)*w/2, ay=(1-a.y)*h/2;
  if(Math.hypot(ax-p.x,ay-p.y)>12){ink.beginPath(); ink.moveTo(ax,ay); ink.lineTo(p.x,p.y); ink.stroke(); ink.beginPath(); ink.arc(ax,ay,2,0,7); ink.fill()}}
 for(const p of put)ink.clearRect(p.x-p.w/2,p.y-p.h/2,p.w,p.h)};
function draw(){if(!q)q=requestAnimationFrame(()=>{q=0; R.render(S,cam); labels()})}
const fit=()=>{R.setSize(innerWidth,innerHeight);cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix();draw()}; addEventListener('resize',fit); ctl.addEventListener('change',draw);
let hi=null,pickedPart=null,dn=[0,0]; R.domElement.addEventListener('pointerdown',e=>dn=[e.clientX,e.clientY]);
const hot=new THREE.MeshLambertMaterial({color:'#ff7a00',side:THREE.DoubleSide,flatShading:true,clippingPlanes:[clip],polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-4});
const hit=e=>{const r=new THREE.Raycaster(); r.setFromCamera(new THREE.Vector2(e.clientX/innerWidth*2-1,1-e.clientY/innerHeight*2),cam);
 const k=r.intersectObjects(meshes.filter(m=>m.userData.al>=.4&&seen(m)),false).find(k=>clip.distanceToPoint(k.point)>=0); if(!k)return; const u=k.object.userData; let i=u.first.length-1; while(u.first[i]>k.faceIndex)i--; return {mesh:k.object,part:u.list[i],node:u.node}};
R.domElement.addEventListener('click',e=>{if(Math.hypot(e.clientX-dn[0],e.clientY-dn[1])>4)return; const k=hit(e); if(hi)hi.removeFromParent(); hi=null; pickedPart=k&&k.part!==pickedPart?k.part:null; document.body.classList.toggle('picked',!!pickedPart);
 if(pickedPart){const p=k.part; hi=new THREE.Mesh(geo([p])[0],hot); k.mesh.parent.add(hi); $('info').textContent=`${p[0]}\n${p[1]}\n${p[10].join(' × ')}mm   ${p[11]} cm³`; $('info').style.whiteSpace='pre-wrap'} draw()});
R.domElement.addEventListener('dblclick',e=>{const k=hit(e), g=k&&nodeUp(k.node); if(g)g[1].click()});
const first=Q.get('scene')||H.scene; $('scene').value=H.scenes[first]?first:H.scene; fit(); show($('scene').value); cut();
if(Q.get('step')==='last')for(const g of go)if(g[9]&&!g[7].hidden)g[2](g[0].stops.at(-1));
$('info').textContent='Drag to orbit, right-drag to pan, scroll to zoom. Click a part for its name and size.'+(H.motions.length?' Double-click a moving part to animate it.':'');
document.body.dataset.ready=1; window.__v={THREE,go,st,meshes,nodes,cam,show,seen,H,calls:()=>R.info.render.calls};
})().catch(e=>{document.getElementById('info').textContent='Viewer failed: '+e.message;document.body.className='';throw e});

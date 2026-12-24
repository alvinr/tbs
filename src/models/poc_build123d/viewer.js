// SPDX-License-Identifier: AGPL-3.0-only
// © 2026 Alvin Richards
(async()=>{
const {THREE,OrbitControls}=T3, $=q=>document.getElementById(q), Q=new URLSearchParams(location.search);
if(Q.has('embed')) document.body.className='embed';
let zip;
if($('blob')) zip=new Blob([Uint8Array.from(atob($('blob').textContent),c=>c.charCodeAt(0))]);
else { const m=Q.get('m')||''; if(!/^[a-z0-9-]+$/.test(m)) throw Error('no model named'); const r=await fetch(m+'.bin'); if(!r.ok) throw Error(m+'.bin: HTTP '+r.status); zip=await r.blob(); }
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

// assembly tree; rotz and hidden come from the generator's own Dynamic Component formulas
let q=0; const labs=[], st={}; for(const m of H.motions) st[m.key]=m.stops[0];
const nodes=H.nodes.map(n=>{const g=new THREE.Group(); g.matrixAutoUpdate=false; const body=new THREE.Group(); body.matrixAutoUpdate=false; body.matrix.copy(mat4(n.shift)); g.add(body);
 return {g,body,T:mat4(n.T),rot:n.rotz&&new Function('st','return '+n.rotz),hid:n.hidden&&new Function('st','return '+n.hidden)}});
for(const l of Object.values(H.steps||{}))for(const p of l)if(p.node!=null)Object.assign(nodes[p.node],{hid:null,fade:p.fit?0:1,lift:0,mats:[]});   // these parts follow their step, not a switch at half travel
H.nodes.forEach((n,k)=>(n.parent===null?S:nodes[n.parent].g).add(nodes[k].g));
const pose=()=>{for(const n of nodes){n.g.matrix.copy(n.T); if(n.rot){n.g.matrix.makeRotationZ(n.rot(st)*Math.PI/180).setPosition(new THREE.Vector3().setFromMatrixPosition(n.T))} n.g.visible=!(n.hid&&n.hid(st)); if(n.mats){n.g.matrix.multiply(new THREE.Matrix4().makeTranslation(0,0,n.lift)); n.g.visible=n.fade>0; for(const [m,o] of n.mats)m.opacity=o*n.fade}} draw()};

for(const p of H.parts){
 const [name,comp,tag,node,rgb,al,v0,vn,i0,inn]=p, g=new THREE.BufferGeometry();
 g.setAttribute('position',new THREE.BufferAttribute(V.subarray(v0*3,(v0+vn)*3),3)); g.setIndex(new THREE.BufferAttribute(I.subarray(i0,i0+inn),1));
 const fades=nodes[node].mats, key=rgb+'/'+al+(fades?'/'+node:''), made=!mats[key];
 const m=mats[key]??=new THREE.MeshLambertMaterial({color:new THREE.Color().setRGB(...rgb.map(c=>c/255),THREE.SRGBColorSpace),transparent:al<1||!!fades,opacity:al,depthWrite:al>=1,side:THREE.DoubleSide,flatShading:true,clippingPlanes:[clip],polygonOffset:al<1,polygonOffsetFactor:1,polygonOffsetUnits:64});
 if(fades&&made)fades.push([m,al]);
 const o=new THREE.Mesh(g,m); o.userData=p; nodes[node].body.add(o); meshes.push(o); on[tag]=true;
 if(al>=1) o.add(new THREE.LineSegments(new THREE.EdgesGeometry(g,28),fades?(nodes[node].line??=(()=>{const l=line.clone(); l.clippingPlanes=[clip]; fades.push([l,line.opacity]); return l})()):line));
}
for(const [x,y,z,dx,dy,dz,text,tag] of H.labels){
 const a=new THREE.Vector3(x,y,z), b=new THREE.Vector3(x+dx,y+dy,z+dz), l=new THREE.Line(new THREE.BufferGeometry().setFromPoints([a,b]),new THREE.LineBasicMaterial({color:'#111',depthTest:false}));
 S.add(l); on[tag]=true; const e=document.createElement('div'); e.className='lab'; e.textContent=text; document.body.append(e); labs.push([b,e,tag,l]);}
const boxes={}; for(const t of Object.keys(on).sort()){const l=document.createElement('label'), c=document.createElement('input'); c.type='checkbox'; c.onchange=()=>{on[t]=c.checked;tagsOn()}; l.append(c,' '+(t||'(untagged)')); $('tags').append(l); boxes[t]=c;}
const tagsOn=()=>{for(const m of meshes)m.visible=on[m.userData[2]]; for(const l of labs)l[3].visible=on[l[2]]; draw()};
// keep the scene's viewing direction, and set the distance so its focus parts fill the window beside the panel
const frame=s=>{S.updateMatrixWorld(true); const own=meshes.filter(m=>s.focus.includes(m.userData[2])).map(m=>new THREE.Box3().setFromObject(m)), b=new THREE.Box3(); for(const o of own)b.union(o);
 const u=$('ui').getBoundingClientRect(), pad=u.height>innerHeight*.4&&u.right<innerWidth*.4?u.right:0, c=b.getCenter(new THREE.Vector3()), tv=Math.tan(cam.fov*Math.PI/360), th=tv*(innerWidth-pad)/innerHeight;
 const d=cam.position.clone().sub(ctl.target).normalize(), r=new THREE.Vector3(0,0,1).cross(d).normalize(), up=d.clone().cross(r); let far=0;
 for(const o of own)for(let k=0;k<8;k++){const p=new THREE.Vector3(k&1?o.max.x:o.min.x,k&2?o.max.y:o.min.y,k&4?o.max.z:o.min.z).sub(c); far=Math.max(far,Math.abs(p.dot(r))/th+p.dot(d),Math.abs(p.dot(up))/tv+p.dot(d))}
 far/=s.zoom; c.addScaledVector(r,-pad*far*tv/innerHeight); ctl.target.copy(c); cam.position.copy(c).addScaledVector(d,far)};
const show=n=>{const s=H.scenes[n]; for(const t in on)on[t]=boxes[t].checked=s.on.includes(t); const e=s.eye||H.eye,a=s.at||H.at; cam.position.set(...e); ctl.target.set(...a); if(s.focus)frame(s); ctl.update(); tagsOn()};
for(const n in H.scenes)$('scene').add(new Option(n)); $('scene').onchange=e=>show(e.target.value);

// motion: a button steps through the ANIMATE stops, the slider holds any position between them
const go=[], locks=()=>{for(const [key,on,need,why] of H.locks||[]){const a=go.find(g=>g[0].key===key), b=go.find(g=>g[0].key===on); if(!a||!b)continue;
  const no=b[5]()!==need; a[1].disabled=a[3].disabled=no; a[6].textContent=no?why:''}};
for(const m of H.motions){const h=document.createElement('h2'), b=document.createElement('button'), r=document.createElement('input'); h.textContent=m.label; b.textContent='Animate';
 Object.assign(r,{type:'range',min:Math.min(...m.stops),max:Math.max(...m.stops),step:.005,value:m.stops[0]}); r.setAttribute('aria-label',m.label);
 const steps=H.steps?.[m.key], say=steps&&document.createElement('div'), total=steps&&steps.reduce((a,p)=>a+p.sec,0);
 // stepped motion: the slider runs over the whole sequence, and the panel turns only inside its own step
 let back=false, home=null; const staged=v=>{let t=v*total, now=-1; steps.forEach((p,k)=>{const x=Math.min(1,Math.max(0,t/p.sec)), n=nodes[p.node]; t-=p.sec; if(x>0&&x<1)now=k;
   if(p.turn){const o=go.find(g=>g[0].key===p.turn); if(!o)return; if(v>0&&home===null){home=st[p.turn];o[4]()} if(home!==null)st[p.turn]=o[3].value=home+(p.to-home)*x*x*(3-2*x); if(v<=0)home=null;
     o[1].disabled=o[3].disabled=v>0; o[1].textContent=v>0?'Locked':'Animate'}
   else if(p.swing){st[m.key]=m.stops[0]+(m.stops.at(-1)-m.stops[0])*x*x*(3-2*x); n.fade=x>0?0:1}
   else if(p.fit)n.fade=x; else{n.lift=p.lift*Math.min(1,x/.6); n.fade=1-Math.max(0,x-.6)/.4; if(x>=1)n.fade=0}});
  say.textContent=v<=0?'Deployed':v>=1?'Transport':now<0?'':back?`Step ${steps.length-now} of ${steps.length}: ${steps[now].back}`:`Step ${now+1} of ${steps.length}: ${steps[now].text}`};
 let i=0,run=0,at=m.stops[0]; const set=v=>{if(v!==at)back=v<at; at=v; if(steps)staged(v); else st[m.key]=v; r.value=v; locks(); pose()}; r.oninput=()=>{run++;set(+r.value)};
 b.onclick=()=>{i=(i+1)%m.stops.length; if(m.stops[i]===at)i=(i+1)%m.stops.length; const a=at,z=m.stops[i],ms=steps?total*1000*Math.abs(z-a):1200,id=++run; if(matchMedia('(prefers-reduced-motion: reduce)').matches)return set(z); const t0=performance.now(); const f=t=>{if(id!==run)return; const k=Math.min(1,(t-t0)/ms); set(a+(z-a)*(steps?k:k*k*(3-2*k))); if(k<1)requestAnimationFrame(f)}; requestAnimationFrame(f)};
 $('motions').append(h,b,r); if(steps){say.className='say';$('motions').append(say);staged(at)} const why=document.createElement('div'); why.className='why'; $('motions').append(why); go.push([m,b,set,r,()=>run++,()=>at,why]);}
locks();
const nodeUp=k=>{while(k!==null&&k!==undefined){const g=go.find(g=>g[0].node===k||H.nodes[k].rotz?.includes('"'+g[0].key+'"')); if(g)return g; k=H.nodes[k].parent}};

const lim=new THREE.Box3(); pose(); S.updateMatrixWorld(true); lim.setFromObject(S);
const cut=()=>{const a=$('axis').value; if(a===''){clip.constant=1e6;$('cutv').textContent=''}else{const l=lim.min.getComponent(+a),h=lim.max.getComponent(+a),v=l+(h-l)*$('cut').value/1000; clip.normal.set(0,0,0).setComponent(+a,-1); clip.constant=v; $('cutv').textContent='at '+Math.round(v)+'mm'}draw()};
$('axis').onchange=$('cut').oninput=cut;
function draw(){if(!q)q=requestAnimationFrame(()=>{q=0; R.render(S,cam); const w=innerWidth,h=innerHeight; const put=[]; for(const [b,e,t] of labs){const p=b.clone().project(cam), v=on[t]&&p.z<1; e.style.display=v?'':'none'; if(v)put.push([(p.x+1)*w/2,(1-p.y)*h/2,e,e.offsetWidth,e.offsetHeight])}
 put.sort((a,b)=>a[1]-b[1]); put.forEach((a,i)=>{for(const b of put.slice(0,i).sort((x,y)=>x[1]-y[1]))if(Math.abs(a[0]-b[0])<(a[3]+b[3])/2+4&&Math.abs(a[1]-b[1])<(a[4]+b[4])/2+3)a[1]=b[1]+(a[4]+b[4])/2+3; a[2].style.transform=`translate(${a[0]}px,${a[1]}px) translate(-50%,-50%)`})})}
const fit=()=>{R.setSize(innerWidth,innerHeight);cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix();draw()}; addEventListener('resize',fit); ctl.addEventListener('change',draw);
let hi=null,old=null,dn=[0,0]; R.domElement.addEventListener('pointerdown',e=>dn=[e.clientX,e.clientY]);
const hit=e=>{const r=new THREE.Raycaster(); r.setFromCamera(new THREE.Vector2(e.clientX/innerWidth*2-1,1-e.clientY/innerHeight*2),cam); const vis=o=>{for(;o;o=o.parent)if(!o.visible)return false;return true};
 return r.intersectObjects(meshes.filter(m=>m.userData[5]>=.4&&vis(m)),false).find(k=>clip.distanceToPoint(k.point)>=0)};
R.domElement.addEventListener('click',e=>{if(Math.hypot(e.clientX-dn[0],e.clientY-dn[1])>4)return; const k=hit(e); if(hi)hi.material=old; hi=null;
 if(k){hi=k.object;old=hi.material;hi.material=old.clone();hi.material.color.set('#ff7a00');hi.material.clippingPlanes=[clip]; const p=hi.userData; $('info').textContent=`${p[0]}\n${p[1]}\n${p[10].join(' × ')}mm   ${p[11]} cm³`; $('info').style.whiteSpace='pre-wrap'} draw()});
R.domElement.addEventListener('dblclick',e=>{const k=hit(e), g=k&&nodeUp(k.object.userData[3]); if(g)g[1].click()});
const first=Q.get('scene')||H.scene; $('scene').value=H.scenes[first]?first:H.scene; show($('scene').value); cut(); fit();
$('info').textContent='Drag to orbit, right-drag to pan, scroll to zoom. Click a part for its name and size.'+(H.motions.length?' Double-click a moving part to animate it.':'');
document.body.dataset.ready=1; window.__v={THREE,go,st,meshes,nodes};
})().catch(e=>{document.getElementById('info').textContent='Viewer failed: '+e.message;document.body.className='';throw e});

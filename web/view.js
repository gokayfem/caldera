import * as T from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
const $=id=>document.getElementById(id), data=JSON.parse($('source').textContent), rows=data.rows;
$('source').remove();
let id=0, mode='studio', map=0, selects=[], pins=[], allChannels=[], modal=$('over'), viewport=$('viewport');
const names=['Color','Normal','Height','Roughness','Metallic','AO'],longNames=['Base color · sRGB','Tangent normal · OpenGL +Y','Height · 16 bit','Roughness','Metallic','Ambient occlusion'];
const n=i=>String(i+1).padStart(2,'0');
const btn=(par,text,fun)=>{const b=document.createElement('button');b.textContent=text;b.onclick=fun;$(par).append(b);return b};
function img(url){const a=new Image();a.src=url;a.alt='';a.draggable=false;return a}
function src(s){return 'data:image/webp;base64,'+s}
function select(i){
  id=(i+rows.length)%rows.length;
  const r=rows[id];
  $('category').textContent=n(id)+'  /  '+r.kind;
  $('name').textContent=r.name;$('note').textContent=r.note;
  $('ball').src=src(r.render);$('ball').alt=r.name+' in the studio';
  $('caption').textContent=n(id)+'    '+r.name+'   /   '+r.kind;
  selects.forEach((el,i)=>el.classList.toggle('active',i===id));
  pins.forEach((el,i)=>el.classList.toggle('active',i%rows.length===id));
  let rail=$('rail'),b=selects[id];
  rail.scrollLeft=b.offsetLeft-rail.offsetLeft-rail.clientWidth*.5+b.clientWidth*.5;
  allChannels.forEach((b,j)=>b.firstChild.src=src(r.maps[j]));
  setMode(mode);
}
for(const k of ['field','bigscene']){
  $(k).style.backgroundImage='url("data:image/jpeg;base64,'+data.scene+'")';
  rows.forEach((r,j)=>{
    let b=btn(k,k==='field'?'':n(j),()=>{select(j);if(k==='bigscene'){modal.close();window.scrollTo(0,0)}});
    const [x,y]=r.center;
    b.className='pin '+(x>1430?'east':x<430?'west':'');b.style.left=x/19.2+'%';b.style.top=y/10.8+'%';
    b.setAttribute('aria-label',r.name);b.dataset.label=r.name;pins.push(b);
  })
}
rows.forEach((r,j)=>{
  let a=btn('rail','',()=>{select(j);window.scrollTo(0,0)});
  a.title=n(j)+'  '+r.name;a.setAttribute('aria-label',r.name);a.append(img(src(r.thumb)));selects.push(a);
});
names.forEach((k,j)=>{
  let m=btn('maps',k,()=>{map=j;setMode('maps');if(window.innerWidth<=850)viewport.scrollIntoView({block:'center'})});
  m.title=longNames[j];m.prepend(new Image());allChannels.push(m);
});
function index(filter){
  $('grid').replaceChildren();
  Array.from($('filters').children).forEach(b=>b.classList.toggle('active',filter===b.textContent));
  rows.forEach((r,i)=>{
    if(filter!=='All'&&r.kind!==filter)return;
    let a=btn('grid',r.name,()=>{modal.close();select(i);window.scrollTo(0,0)});a.prepend(img(src(r.render)));
  })
}
for(const k of ['All',...new Set(rows.map(r=>r.kind))])btn('filters',k,()=>index(k));
function show(scene){
  $('heading').textContent=scene?'The bathhouse':'Material index';
  $('bigscene').hidden=$('caption').hidden=!scene;$('filters').hidden=$('grid').hidden=scene;
  if(!scene)index('All');modal.showModal();modal.scrollTop=0;
}
$('sceneOpen').onclick=$('expandScene').onclick=()=>show(true);
$('indexOpen').onclick=()=>show(false);$('close').onclick=()=>modal.close();
modal.onclick=e=>{if(e.target===modal&&e.clientX<modal.getBoundingClientRect().left)modal.close()};
$('next').onclick=()=>select(id+1);$('previous').onclick=()=>select(id-1);
window.onkeydown=e=>{
  if(modal.open||e.target.tagName==='INPUT')return;
  if(e.key==='ArrowRight')select(id+1);
  if(e.key==='ArrowLeft')select(id-1);
  if(e.key==='Escape')setMode('studio')
};
document.querySelectorAll('[data-mode]').forEach(b=>b.onclick=()=>setMode(b.dataset.mode));
let renderer,stage,camera,mesh,rig,boot,version=0,angle=0,tilt=.34,active=[],drag;
function setMode(m){
  mode=m;version++;
  viewport.className=mode;
  $('ball').hidden=mode!=='studio';$('live').hidden=$('tools').hidden=mode!=='relight';$('plate').hidden=mode!=='maps';
  $('loading').hidden=true;
  document.querySelectorAll('[data-mode]').forEach(b=>b.classList.toggle('active',b.dataset.mode===mode));
  allChannels.forEach((b,j)=>b.classList.toggle('active',j===map&&mode==='maps'));
  if(mode==='maps'){$('plate').src=src(rows[id].maps[map]);$('plate').alt=longNames[map]}
  $('hint').textContent=mode==='relight'?'Drag to orbit':mode==='studio'?'Click to magnify':longNames[map]+'  /  preview';
  if(m==='relight')relight(version);
}
function point(e){
  const r=viewport.getBoundingClientRect();
  const pos=(e.clientX-r.left)/r.width*100+'% '+(e.clientY-r.top)/r.height*100+'%';
  $(mode==='studio'?'ball':'plate').style.transformOrigin=pos
}
viewport.onclick=e=>{if(mode!=='relight'){point(e);viewport.classList.toggle('zoom')}};
viewport.onpointerdown=e=>{if(mode==='relight'){drag=[e.clientX,e.clientY,angle,tilt];viewport.setPointerCapture(e.pointerId)}};
viewport.onpointermove=e=>{
  if(mode!=='relight')return point(e);
  if(!drag)return;
  angle=drag[2]-(e.clientX-drag[0])*.009;
  tilt=Math.max(.035,Math.min(1.48,drag[3]+(e.clientY-drag[1])*.007));draw()
};
viewport.onpointerup=viewport.onpointercancel=()=>drag=null;
async function init(){
  renderer=new T.WebGLRenderer({canvas:$('live'),alpha:true,antialias:true});
  renderer.setPixelRatio(Math.min(2,window.devicePixelRatio));
  renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.08;
  stage=new T.Scene();
  const pm=new T.PMREMGenerator(renderer), room=new RoomEnvironment();
  stage.environment=pm.fromScene(room,.025).texture;room.dispose();pm.dispose();
  stage.environmentIntensity=.47;
  camera=new T.PerspectiveCamera(21.25,1,.2,32);
  rig=new T.Group();stage.add(rig);
  function light(color,i,x,y,z){let l=new T.DirectionalLight(color,i);l.position.set(x,y,z);rig.add(l)}
  light(0xffead1,2.42,-3,4,3);light(0xc5e4ff,2.68,2,2,-3);light(0xf9f5ed,.43,3,2,3);
  const bits=Uint8Array.from(atob(data.form),c=>c.charCodeAt(0));data.form=null;
  const file=await new Response(new Blob([bits]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  const [v,n]=new Uint32Array(file,0,2),a=new Float32Array(file,8,v*8),index=new Uint32Array(file,8+v*32,n);
  const geometry=new T.BufferGeometry();
  for(const [name,offset,item] of [['position',0,3],['normal',3,3],['uv',6,2]]){
    let array=new Float32Array(v*item);
    for(let j=0;j<v;j++)for(let k=0;k<item;k++)array[j*item+k]=a[j*8+offset+k];
    geometry.setAttribute(name,new T.BufferAttribute(array,item));
  }
  geometry.setIndex(new T.BufferAttribute(index,1));geometry.rotateX(-Math.PI/2);geometry.translate(0,-.965,0);
  mesh=new T.Mesh(geometry,new T.MeshPhysicalMaterial());stage.add(mesh);
  const pad=document.createElement('canvas');pad.width=pad.height=192;
  const ctx=pad.getContext('2d'),grad=ctx.createRadialGradient(96,96,0,96,96,96);
  grad.addColorStop(0,'#000');grad.addColorStop(.53,'#000f');grad.addColorStop(.68,'#0007');grad.addColorStop(1,'#0000');
  ctx.fillStyle=grad;ctx.fillRect(0,0,192,192);
  const shadow=new T.Mesh(new T.PlaneGeometry(2.94,2.94),new T.MeshBasicMaterial({map:new T.CanvasTexture(pad),transparent:true,opacity:.94,depthWrite:false}));
  shadow.rotation.x=-Math.PI/2;shadow.position.y=-.967;stage.add(shadow);
  new ResizeObserver(()=>{renderer.setSize(viewport.clientWidth,viewport.clientWidth,false);draw()}).observe(viewport);
  renderer.setSize(viewport.clientWidth,viewport.clientWidth,false);
}
async function relight(tok){
  $('loading').textContent='Preparing studio…';$('loading').hidden=false;
  try{
    boot??=init();await boot;if(tok!==version)return;
    const r=rows[id],loader=new T.TextureLoader();
    const maps=await Promise.all(r.maps.map(s=>loader.loadAsync(src(s))));
    if(tok!==version){maps.forEach(t=>t.dispose());return}
    active.forEach(t=>t.dispose());active=maps;
    maps.forEach(t=>{t.wrapT=t.wrapS=T.RepeatWrapping;t.anisotropy=4});
    let [map,normalMap,displacementMap,roughnessMap,metalnessMap,aoMap]=maps;
    map.colorSpace=T.SRGBColorSpace;
    const trans=r.kind==='Optical',coat=['marble','tile','celadon','wetrock','walnut','slate','leaf'].includes(r.tag);
    mesh.material.dispose();
    mesh.material=new T.MeshPhysicalMaterial({map,normalMap,roughnessMap,metalnessMap,displacementMap,aoMap,aoMapIntensity:.45,metalness:1,roughness:1,
      clearcoat:coat?.22:0,clearcoatRoughness:.16,clearcoatNormalMap:coat?normalMap:null,
      transmission:trans?.91:0,thickness:1.2,ior:r.tag==='water'?1.333:1.51,
      sheen:r.kind==='Fibre'?.19:0,sheenColor:0xc5ae95});
    draw();$('loading').hidden=true
  }catch(e){console.warn(e);$('loading').textContent='Relighting requires WebGL 2 in a current browser. Studio and Maps remain available.'}
}
function draw(){
  if(!mesh||mode!=='relight')return;
  let s=Number($('relief').value)/100,m=mesh.material;
  m.normalScale.setScalar(.93*s);m.clearcoatNormalScale.setScalar(s);
  m.displacementScale=rows[id].depth*.51*s;m.displacementBias=-.5*m.displacementScale;
  m.roughness=Number($('rough').value)/100;
  stage.environmentRotation.y=rig.rotation.y=Number($('light').value)*Math.PI/180;
  camera.position.setFromSphericalCoords(7.75,Math.PI/2-tilt,angle);camera.lookAt(0,0,0);
  renderer.render(stage,camera)
}
for(let id of ['light','relief','rough'])$(id).oninput=draw;
$('reset').onclick=()=>{angle=0;tilt=.34;$('light').value=0;$('rough').value=$('relief').value=100;draw()};
select(0);

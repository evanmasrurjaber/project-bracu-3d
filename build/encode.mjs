// Compresses data/pack for the browser: meshopt and gzip for geometry, WebP for pictures. Output: web/public/data
// The files are split in the order a visitor needs them. First: campus.bin and city.bin (shapes) with light_<time>.bin for the starting time of day. Then,
// while the campus is already on the screen: leaves.bin with leaflight_<time>.bin, and the light files of the other times of day (see web/src/data.js)
import fs from 'node:fs';import path from 'node:path';import zlib from 'node:zlib';import {fileURLToPath} from 'node:url';import {createRequire} from 'node:module';
const R=path.join(path.dirname(fileURLToPath(import.meta.url)),'..'),I=R+'/data/pack/',O=(process.env.CAMPUS_OUT||R+'/web/public/data')+'/';fs.mkdirSync(O,{recursive:true});
const {MeshoptEncoder:ME}=createRequire(R+'/web/package.json')('meshoptimizer');const sharp=createRequire(R+'/.tools/node/package.json')('sharp');await ME.ready;
const what=process.argv[2]||'all';const man=JSON.parse(fs.readFileSync(I+'manifest.json'));const raw=d=>new Uint8Array(fs.readFileSync(I+d.name+'.raw'));const u8=a=>new Uint8Array(a.buffer,a.byteOffset,a.byteLength);
if(what==='geo'||what==='all'){
 const files={};const put=(f,b)=>{const L=files[f]||(files[f]={parts:[],size:0});const o=L.size;L.parts.push(b);L.size+=(b.length+3)&~3;return{f,o,s:b.length}};
 const IDS=JSON.parse(fs.readFileSync(R+'/build/light.json')).presets.map(p=>p.id);
 // one time of day of the baked light: brightness, red/green, blue/green. o is where the 12 light bytes start (4 for the city: brightness only)
 const hour=(b,n,st,o,h,tint)=>{const q=new Uint8Array(n*4);for(let i=0;i<n;i++){q[i*4]=b[i*st+o+h];if(tint){q[i*4+1]=b[i*st+o+4+h*2];q[i*4+2]=b[i*st+o+5+h*2]}}return q};
 const mesh=(file,P,cut)=>{for(const p of P){const v=raw(p.v),st=p.v.stride,ix=new Uint32Array(raw(p.i).buffer);
   const [remap,uniq]=ME.reorderMesh(ix,true,true);const nv=new Uint8Array(uniq*st);for(let i=0;i<p.v.n;i++){const r=remap[i];if(r!==0xffffffff)nv.set(v.subarray(i*st,i*st+st),r*st)}
   const w=uniq>65535?4:2,ia=w===4?u8(ix):u8(new Uint16Array(ix));let sv=nv,ss=st;
   if(cut){ss=st-cut.n;sv=new Uint8Array(uniq*ss);for(let i=0;i<uniq;i++){sv.set(nv.subarray(i*st,i*st+cut.o),i*ss);sv.set(nv.subarray(i*st+cut.o+cut.n,i*st+st),i*ss+cut.o)}p.l=IDS.map((id,h)=>put('light_'+id,ME.encodeVertexBuffer(hour(nv,uniq,st,cut.o,h,cut.n>4),uniq,4)))}
   p.v={...put(file,ME.encodeVertexBuffer(sv,uniq,ss)),n:uniq,st:ss};p.i={...put(file,ME.encodeIndexBuffer(ia,ix.length,w)),n:ix.length,w}}};
 mesh('campus',man.campus.parts,{o:12,n:12});mesh('city',man.city.parts,{o:12,n:4});mesh('city',man.flat.parts);
 const vec=(o,k,file)=>{const d=o[k],b=raw(d);const st=d.stride,pad=(st+3)&~3;let q=b;if(pad!==st){q=new Uint8Array(d.n*pad);for(let i=0;i<d.n;i++)q.set(b.subarray(i*st,i*st+st),i*pad)}o[k]={...put(file,ME.encodeVertexBuffer(q,d.n,pad)),n:d.n,st:pad,real:st}};
 // leaves: grouped into squares of 34 m, inside a square sorted by place so that neighbours pack well. The viewer shuffles each square again, so
 // that drawing only the first part of it thins it evenly
 const cards=()=>{const d=man.cards,b=raw(d),st=d.stride,n=d.n,v=new DataView(b.buffer),o=man.campus.org,q=man.campus.step,spread=x=>{x&=1023;x=(x|x<<16)&0x30000ff;x=(x|x<<8)&0x300f00f;x=(x|x<<4)&0x30c30c3;return(x|x<<2)&0x9249249},near=(x,y,z)=>(spread(x>>6)|spread(y>>6)<<1|spread(z>>6)<<2)*262144+(spread(x&63)|spread(y&63)<<1|spread(z&63)<<2);
  const cell=new Int32Array(n),key=new Float64Array(n);for(let i=0;i<n;i++){const x=v.getUint16(i*st,true),y=v.getUint16(i*st+2,true),z=v.getUint16(i*st+4,true);cell[i]=Math.floor((x*q+o[0]+150)/34)*16+Math.floor((y*q+o[1]+130)/34);key[i]=near(x,y,z)}
  const ord=Uint32Array.from({length:n},(_,i)=>i).sort((a,c)=>cell[a]-cell[c]||key[a]-key[c]||a-c),s=new Uint8Array(n*20),full=new Uint8Array(n*st),G=[];ord.forEach((k,i)=>{s.set(b.subarray(k*st,k*st+20),i*20);full.set(b.subarray(k*st,k*st+st),i*st);if(!i||cell[k]!==cell[ord[i-1]])G.push([i,0]);G.at(-1)[1]++});
  man.cards={...put('leaves',ME.encodeVertexBuffer(s,n,20)),n,st:20,groups:G,l:IDS.map((id,h)=>put('leaflight_'+id,ME.encodeVertexBuffer(hour(full,n,st,20,h,true),n,4)))}};
 const trees=()=>{const T=man.trees;T.models=T.models.map(m=>({scale:m.scale,v:{...put('campus',ME.encodeVertexBuffer(raw(m.v),m.v.n,16)),n:m.v.n,st:16},i:{...put('campus',ME.encodeIndexBuffer(raw(m.i),m.i.n,4)),n:m.i.n,w:4},c:{...put('campus',ME.encodeVertexBuffer(raw(m.c),m.c.n,56)),n:m.c.n,st:56}}));
  for(const k of ['light','crowns']){const d=T[k],b=raw(d);T[k]={n:d.n,l:IDS.map((id,h)=>put('light_'+id,ME.encodeVertexBuffer(hour(b,d.n,12,0,h,true),d.n,4)))}}};
 vec(man.mid,'pts','city');vec(man.mid,'cnt','city');vec(man.mid,'h','city');vec(man,'far','city');vec(man,'wtrees','city');vec(man,'lamps','campus');cards();trees();
 for(const g of [...man.figs.people,...man.figs.trees]){g.v={...put('city',ME.encodeVertexBuffer(new Uint8Array(fs.readFileSync(R+`/data/pack_figs/${g.name}_v.raw`)),g.v,28)),n:g.v,st:28};const ib=new Uint8Array(fs.readFileSync(R+`/data/pack_figs/${g.name}_i.raw`));g.i={...put('city',ME.encodeIndexBuffer(ib,g.i,2)),n:g.i,w:2}}
 for(const [f,L] of Object.entries(files)){const b=new Uint8Array(L.size);let o=0;for(const p of L.parts){b.set(p,o);o+=(p.length+3)&~3}const z=zlib.gzipSync(b,{level:9});fs.writeFileSync(O+f+'.bin',z);console.log((f+'.bin').padEnd(24),(z.length/1e6).toFixed(2)+' MB')}
 man.light=JSON.parse(fs.readFileSync(R+'/build/light.json')).presets;fs.writeFileSync(O+'manifest.json',JSON.stringify(man));}
if(what==='pics'||what==='all'){
 const meta=JSON.parse(fs.readFileSync(R+'/data/tex/meta.json'));const jobs=[];const T=R+'/data/tex/';
 for(const [k,m] of Object.entries(meta)){const s=m.size;jobs.push(sharp(fs.readFileSync(T+k+'_n.raw'),{raw:{width:s,height:s,channels:3}}).webp({quality:88}).toFile(O+k+'_n.webp'));if(k!=='water')jobs.push(sharp(fs.readFileSync(T+k+'_c.raw'),{raw:{width:s,height:s,channels:4}}).removeAlpha().webp({quality:86}).toFile(O+k+'_c.webp'))}
 // leaf sheets (climbers and shrubs, trees): bleed colour outwards under the transparent parts so edges never show dark fringes
 for(const [src,to] of [['leaf','leaf'],['tree','tree']]){const L=await sharp(T+src+'_color.png').ensureAlpha().raw().toBuffer({resolveWithObject:true});const W=L.info.width,H=L.info.height,d=L.data;const rgb=new Float32Array(W*H*3),w=new Float32Array(W*H);for(let i=0;i<W*H;i++){const a=d[i*4+3]/255;w[i]=a>.5?1:0;for(let c=0;c<3;c++)rgb[i*3+c]=d[i*4+c]*w[i]}
 let cw=W,ch=H,lv=[[rgb,w,W,H]];while(cw>4){const [r0,w0]=lv.at(-1),nw=cw>>1,nh=ch>>1,r1=new Float32Array(nw*nh*3),w1=new Float32Array(nw*nh);for(let y=0;y<nh;y++)for(let x=0;x<nw;x++){let s=0;for(const[dx,dy]of[[0,0],[1,0],[0,1],[1,1]]){const j=(y*2+dy)*cw+x*2+dx;s+=w0[j];for(let c=0;c<3;c++)r1[(y*nw+x)*3+c]+=r0[j*3+c]}w1[y*nw+x]=s}lv.push([r1,w1,nw,nh]);cw=nw;ch=nh}
 const out=Buffer.alloc(W*H*4);for(let y=0;y<H;y++)for(let x=0;x<W;x++){const i=y*W+x;let k=0;while(k<lv.length-1&&lv[k][1][(y>>k)*lv[k][2]+(x>>k)]<=0)k++;const [r,ww,lw]=lv[k],j=(y>>k)*lw+(x>>k);for(let c=0;c<3;c++)out[i*4+c]=ww[j]?r[j*3+c]/ww[j]:90;out[i*4+3]=d[i*4+3]}
 jobs.push(sharp(out,{raw:{width:W,height:H,channels:4}}).webp({quality:88,alphaQuality:90,exact:true}).toFile(O+to+'_c.webp'));jobs.push(sharp(T+src+'_normal.png').flatten({background:{r:128,g:128,b:255}}).resize(1024).webp({quality:85}).toFile(O+to+'_n.webp'))}
 await Promise.all(jobs);let t=0;for(const f of fs.readdirSync(O))t+=fs.statSync(O+f).size;console.log('pictures done; data folder',(t/1e6).toFixed(2)+' MB')}
if(fs.existsSync(I+'watermap.rgb'))await sharp(fs.readFileSync(I+'watermap.rgb'),{raw:{width:768,height:948,channels:3}}).webp({quality:92}).toFile(O+'watermap.webp');
if(what==='maps'||what==='all'){for(const p of ['morning','afternoon','sunset','night'])for(const t of ['site','city']){const f=R+`/data/bake/${p}_${t}.raw`;if(!fs.existsSync(f))continue;const n=Math.round(Math.sqrt(fs.statSync(f).size/3));await sharp(fs.readFileSync(f),{raw:{width:n,height:n,channels:3}}).flip().webp({quality:90}).toFile(O+`lm_${p}_${t}.webp`);console.log('map',p,t,(fs.statSync(O+`lm_${p}_${t}.webp`).size/1024|0)+' KB')}}
{const f=O+'manifest.json';if(fs.existsSync(f)){const m=JSON.parse(fs.readFileSync(f));m.files={};for(const n of fs.readdirSync(O).sort())if(n!=='manifest.json')m.files[n]=fs.statSync(O+n).size;fs.writeFileSync(f,JSON.stringify(m))}}          // sizes, for the loading bar

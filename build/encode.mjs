// Compresses data/pack for the browser: meshopt for geometry, WebP for pictures. Output: web/public/data
import fs from 'node:fs';import path from 'node:path';import {fileURLToPath} from 'node:url';import {createRequire} from 'node:module';
const R=path.join(path.dirname(fileURLToPath(import.meta.url)),'..'),I=R+'/data/pack/',O=R+'/web/public/data/';fs.mkdirSync(O,{recursive:true});
const {MeshoptEncoder:ME}=createRequire(R+'/web/package.json')('meshoptimizer');const sharp=createRequire(R+'/.tools/node/package.json')('sharp');await ME.ready;
const what=process.argv[2]||'all';const man=JSON.parse(fs.readFileSync(I+'manifest.json'));const raw=d=>new Uint8Array(fs.readFileSync(I+d.name+'.raw'));const u8=a=>new Uint8Array(a.buffer,a.byteOffset,a.byteLength);
if(what==='geo'||what==='all'){
 const files={};const put=(f,b)=>{const L=files[f]||(files[f]={parts:[],size:0});const o=L.size;L.parts.push(b);L.size+=(b.length+3)&~3;return{f,o,s:b.length}};
 const mesh=(file,P)=>{for(const p of P){const v=raw(p.v),st=p.v.stride,ix=new Uint32Array(raw(p.i).buffer);
   const [remap,uniq]=ME.reorderMesh(ix,true,true);const nv=new Uint8Array(uniq*st);for(let i=0;i<p.v.n;i++){const r=remap[i];if(r!==0xffffffff)nv.set(v.subarray(i*st,i*st+st),r*st)}
   const w=uniq>65535?4:2,ia=w===4?u8(ix):u8(new Uint16Array(ix));p.v={...put(file,ME.encodeVertexBuffer(nv,uniq,st)),n:uniq,st};p.i={...put(file,ME.encodeIndexBuffer(ia,ix.length,w)),n:ix.length,w}}};
 mesh('campus',man.campus.parts);mesh('city',man.city.parts);mesh('city',man.flat.parts);
 const vec=(o,k,file)=>{const d=o[k],b=raw(d);const st=d.stride,pad=(st+3)&~3;let q=b;if(pad!==st){q=new Uint8Array(d.n*pad);for(let i=0;i<d.n;i++)q.set(b.subarray(i*st,i*st+st),i*pad)}o[k]={...put(file,ME.encodeVertexBuffer(q,d.n,pad)),n:d.n,st:pad,real:st}};
 vec(man.mid,'pts','city');vec(man.mid,'cnt','city');vec(man.mid,'h','city');vec(man,'far','city');vec(man,'wtrees','city');vec(man,'cards','campus');vec(man,'lamps','campus');
 for(const g of [...man.figs.people,...man.figs.trees]){g.v={...put('city',ME.encodeVertexBuffer(new Uint8Array(fs.readFileSync(R+`/data/pack_figs/${g.name}_v.raw`)),g.v,28)),n:g.v,st:28};const ib=new Uint8Array(fs.readFileSync(R+`/data/pack_figs/${g.name}_i.raw`));g.i={...put('city',ME.encodeIndexBuffer(ib,g.i,2)),n:g.i,w:2}}
 for(const [f,L] of Object.entries(files)){const b=new Uint8Array(L.size);let o=0;for(const p of L.parts){b.set(p,o);o+=(p.length+3)&~3}fs.writeFileSync(O+f+'.bin',b);console.log(f+'.bin',(b.length/1e6).toFixed(2)+' MB')}
 man.light=JSON.parse(fs.readFileSync(R+'/build/light.json')).presets;fs.writeFileSync(O+'manifest.json',JSON.stringify(man));}
if(what==='pics'||what==='all'){
 const meta=JSON.parse(fs.readFileSync(R+'/data/tex/meta.json'));const jobs=[];const T=R+'/data/tex/';
 for(const [k,m] of Object.entries(meta)){const s=m.size;jobs.push(sharp(fs.readFileSync(T+k+'_n.raw'),{raw:{width:s,height:s,channels:3}}).webp({quality:88}).toFile(O+k+'_n.webp'));if(k!=='water')jobs.push(sharp(fs.readFileSync(T+k+'_c.raw'),{raw:{width:s,height:s,channels:4}}).removeAlpha().webp({quality:86}).toFile(O+k+'_c.webp'))}
 // leaf sheet: bleed colour outwards under the transparent parts so edges never show dark fringes
 const L=await sharp(T+'leaf_color.png').ensureAlpha().raw().toBuffer({resolveWithObject:true});const W=L.info.width,H=L.info.height,d=L.data;const rgb=new Float32Array(W*H*3),w=new Float32Array(W*H);for(let i=0;i<W*H;i++){const a=d[i*4+3]/255;w[i]=a>.5?1:0;for(let c=0;c<3;c++)rgb[i*3+c]=d[i*4+c]*w[i]}
 let cw=W,ch=H,lv=[[rgb,w,W,H]];while(cw>4){const [r0,w0]=lv.at(-1),nw=cw>>1,nh=ch>>1,r1=new Float32Array(nw*nh*3),w1=new Float32Array(nw*nh);for(let y=0;y<nh;y++)for(let x=0;x<nw;x++){let s=0;for(const[dx,dy]of[[0,0],[1,0],[0,1],[1,1]]){const j=(y*2+dy)*cw+x*2+dx;s+=w0[j];for(let c=0;c<3;c++)r1[(y*nw+x)*3+c]+=r0[j*3+c]}w1[y*nw+x]=s}lv.push([r1,w1,nw,nh]);cw=nw;ch=nh}
 const out=Buffer.alloc(W*H*4);for(let y=0;y<H;y++)for(let x=0;x<W;x++){const i=y*W+x;let k=0;while(k<lv.length-1&&lv[k][1][(y>>k)*lv[k][2]+(x>>k)]<=0)k++;const [r,ww,lw]=lv[k],j=(y>>k)*lw+(x>>k);for(let c=0;c<3;c++)out[i*4+c]=ww[j]?r[j*3+c]/ww[j]:90;out[i*4+3]=d[i*4+3]}
 jobs.push(sharp(out,{raw:{width:W,height:H,channels:4}}).webp({quality:88,alphaQuality:90,exact:true}).toFile(O+'leaf_c.webp'));jobs.push(sharp(T+'leaf_normal.png').flatten({background:{r:128,g:128,b:255}}).resize(1024).webp({quality:85}).toFile(O+'leaf_n.webp'));
 await Promise.all(jobs);let t=0;for(const f of fs.readdirSync(O))t+=fs.statSync(O+f).size;console.log('pictures done; data folder',(t/1e6).toFixed(2)+' MB')}
if(fs.existsSync(I+'watermap.rgb'))await sharp(fs.readFileSync(I+'watermap.rgb'),{raw:{width:768,height:948,channels:3}}).webp({quality:92}).toFile(O+'watermap.webp');
if(what==='maps'||what==='all'){for(const p of ['morning','afternoon','sunset','night'])for(const t of ['site','city']){const f=R+`/data/bake/${p}_${t}.raw`;if(!fs.existsSync(f))continue;const n=Math.round(Math.sqrt(fs.statSync(f).size/3));await sharp(fs.readFileSync(f),{raw:{width:n,height:n,channels:3}}).flip().webp({quality:90}).toFile(O+`lm_${p}_${t}.webp`);console.log('map',p,t,(fs.statSync(O+`lm_${p}_${t}.webp`).size/1024|0)+' KB')}}

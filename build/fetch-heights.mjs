// Google Open Buildings 2.5D Temporal (CC BY 4.0): reads only the part of the 2023 tile around the campus.
// Output: data/heights.bin (uint8, 0.25 m steps) and data/presence.bin (uint8, 0..255), 1 m grid, north-up.
import {inflateSync} from 'node:zlib';import {writeFileSync} from 'node:fs';import {fileURLToPath} from 'node:url';import path from 'node:path';
const ROOT=path.join(path.dirname(fileURLToPath(import.meta.url)),'..');
const URL_='https://storage.googleapis.com/open-buildings-temporal-data/v1/geotiffs/3755c_2023_06_30/tile_XYLMruB9JYI.tif';
const CX=19123,CY=10277,HALF=4000,N=25000,TS=512;           // campus pixel, half window (0.5 m px)
const get=async(a,b)=>{for(let t=0;t<4;t++){try{const r=await fetch(URL_,{headers:{Range:`bytes=${a}-${b}`},signal:AbortSignal.timeout(30000)});if(r.status===206)return Buffer.from(await r.arrayBuffer())}catch{}}throw new Error('range failed '+a)};
const h=await get(0,65535);const T={};let o=h.readUInt32LE(4);const n=h.readUInt16LE(o);o+=2;
for(let i=0;i<n;i++,o+=12){const tag=h.readUInt16LE(o),ty=h.readUInt16LE(o+2),ct=h.readUInt32LE(o+4);T[tag]={ty,ct,v:ty===3&&ct===1?h.readUInt16LE(o+8):h.readUInt32LE(o+8)}}
const arr=async t=>{const b=await get(t.v,t.v+t.ct*4-1);return new Uint32Array(b.buffer.slice(b.byteOffset,b.byteOffset+t.ct*4))};
const [off,cnt]=await Promise.all([arr(T[324]),arr(T[325])]);const across=Math.ceil(N/TS),per=across*across,pred=T[317]?T[317].v:1;
console.log('predictor',pred,'tiles per band',per,'total',off.length);
const S=HALF*2/2;const X0=CX-HALF,Y0=CY-HALF;
const readBand=async s=>{const out=new Float32Array(S*S),w=new Uint8Array(S*S);const jobs=[];for(let r=Math.floor(Y0/TS);r<=Math.floor((Y0+2*HALF-1)/TS);r++)for(let c=Math.floor(X0/TS);c<=Math.floor((X0+2*HALF-1)/TS);c++)jobs.push([r,c]);
  const total=jobs.length;let bytes=0;await Promise.all(Array.from({length:20},async()=>{while(jobs.length){const [r,c]=jobs.pop(),i=s*per+r*across+c;if(!cnt[i])continue;bytes+=cnt[i];let d=inflateSync(await get(off[i],off[i]+cnt[i]-1));
    let f;if(pred===3){const u=Buffer.alloc(d.length),rb=TS*4;for(let y=0;y<TS;y++){const p=y*rb;for(let k=1;k<rb;k++)d[p+k]=(d[p+k]+d[p+k-1])&255;for(let x=0;x<TS;x++)for(let b=0;b<4;b++)u[p+x*4+b]=d[p+(3-b)*TS+x]}d=u}
    f=new Float32Array(d.buffer.slice(d.byteOffset,d.byteOffset+TS*TS*4));
    for(let y=0;y<TS;y++)for(let x=0;x<TS;x++){const gx=(c*TS+x-X0)>>1,gy=(r*TS+y-Y0)>>1;if(gx<0||gy<0||gx>=S||gy>=S)continue;const v=f[y*TS+x];if(v>-1e3&&v<1e4){out[gy*S+gx]+=v;w[gy*S+gx]++}}}}));
  let mn=1e9,mx=-1e9,sum=0;for(let i=0;i<S*S;i++){if(w[i])out[i]/=w[i];mn=Math.min(mn,out[i]);mx=Math.max(mx,out[i]);sum+=out[i]}console.log('band',s,'tiles',total,(bytes/1e6).toFixed(1)+' MB','min',mn.toFixed(2),'max',mx.toFixed(2),'mean',(sum/S/S).toFixed(3));return out};
const bands=[];for(const s of [1,2])bands.push(await readBand(s));
const q=(a,k)=>{const u=new Uint8Array(a.length);for(let i=0;i<a.length;i++)u[i]=Math.max(0,Math.min(255,Math.round(a[i]*k)));return u};
writeFileSync(path.join(ROOT,'data/heights.bin'),q(bands[0],4));writeFileSync(path.join(ROOT,'data/presence.bin'),q(bands[1],255));
writeFileSync(path.join(ROOT,'data/heights.json'),JSON.stringify({size:S,metresPerPixel:1,utmZone:46,utmWest:227964+X0*0.5,utmNorth:2636624-Y0*0.5,heightStep:0.25,source:'Google Open Buildings 2.5D Temporal v1, 2023-06-30, CC BY 4.0'},null,1));console.log('saved',S+'x'+S);

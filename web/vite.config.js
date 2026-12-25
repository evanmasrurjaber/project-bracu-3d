import {defineConfig} from 'vite';import {createHash} from 'node:crypto';import {readdirSync,readFileSync} from 'node:fs';
// a fingerprint of the model files, added to their addresses: a browser that still keeps the files of an older version then asks for the new ones
const D=new URL('./public/data/',import.meta.url),print=()=>{const h=createHash('md5');for(const f of readdirSync(D).sort())h.update(f).update(readFileSync(new URL(f,D)));return h.digest('hex').slice(0,10)};
// "build" makes the small viewer used by "Open the campus.bat" (the model stays in web/public). "build:site" makes one complete folder to upload to a web server.
export default defineConfig(({mode})=>({base:'./',define:{__MODEL__:JSON.stringify(print())},server:{port:5179,strictPort:true},preview:{port:4173},build:{target:'es2022',chunkSizeWarningLimit:1500,copyPublicDir:mode==='site',outDir:mode==='site'?'site':'dist'}}));

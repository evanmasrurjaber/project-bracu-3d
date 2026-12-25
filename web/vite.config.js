import {defineConfig} from 'vite';
// "build" makes the small viewer used by "Open the campus.bat" (the model stays in web/public). "build:site" makes one complete folder to upload to a web server.
export default defineConfig(({mode})=>({base:'./',server:{port:5179,strictPort:true},preview:{port:4173},build:{target:'es2022',chunkSizeWarningLimit:1500,copyPublicDir:mode==='site',outDir:mode==='site'?'site':'dist'}}));

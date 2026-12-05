import fs from 'node:fs';import path from 'node:path';
const root='node_modules/stockfish';
const dirs=[path.join(root,'src'),path.join(root,'bin'),root];
const dir=dirs.find(d=>fs.existsSync(d)&&fs.readdirSync(d).some(x=>/lite-single.*\.js$/.test(x)));
if(!dir)throw Error('Stockfish lite single worker not found');
const files=fs.readdirSync(dir),js=files.find(x=>/lite-single.*\.js$/.test(x));
fs.mkdirSync('public/engine',{recursive:true});
for(const f of files.filter(x=>x.startsWith(js.slice(0,-3))))fs.copyFileSync(path.join(dir,f),path.join('public/engine',f));
fs.writeFileSync('public/engine/entry.json',JSON.stringify(js));

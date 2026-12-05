# Endgame — GitHub copy and paste files

Create each file using the exact path shown. Enable GitHub Actions under Settings → Pages before running the workflow. This is the existing untested prototype, not a completed implementation.

## `package.json`

```json
{"name":"endgame","version":"1.0.0","type":"module","scripts":{"dev":"vite","build":"node scripts/engine.mjs && vite build","preview":"vite preview"},"dependencies":{"chess.js":"^1.4.0","stockfish":"^17.1.0"},"devDependencies":{"vite":"^6.0.0"}}

```

## `vite.config.js`

```js
export default {base:'./'};

```

## `index.html`

```html
<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#171a1d"><link rel="manifest" href="./manifest.webmanifest"><title>Endgame</title></head><body><div id="app"></div><script type="module" src="/src/main.js"></script></body></html>

```

## `src/main.js`

```js
import {Chess} from 'chess.js';import './style.css';
const $=s=>document.querySelector(s), root=$('#app'), base=import.meta.env.BASE_URL;let data=JSON.parse(localStorage.getItem('endgame')||'{"solved":0,"attempts":0,"rating":1000,"history":[],"missed":[]}');const save=()=>localStorage.setItem('endgame',JSON.stringify(data));let game=new Chess(),tab='Home',selected=null,flip=false,mode='',message='',worker,waiting=false,bot=800,puzzle,step=0,all=[],generation=0;const glyph={p:'♟',n:'♞',b:'♝',r:'♜',q:'♛',k:'♚'};const bots=[200,400,800,1000,1800,2000];
function render(){root.innerHTML=`<aside><h2>Endgame<span> / practice</span></h2><nav>${['Home','Puzzles','Openings','Play','Review','Stats'].map(x=>`<button class="${tab===x?'active':''}" data-tab="${x}">${x}</button>`).join('')}</nav></aside><main><header><small>YOUR PRIVATE CHESS STUDIO</small><h1>${tab}</h1></header><section id="content"></section></main>`;document.querySelectorAll('[data-tab]').forEach(b=>b.onclick=()=>{tab=b.dataset.tab;render()});let c=$('#content');if(tab==='Home')c.innerHTML=`<h2>Make your next move.</h2><p>Practice without pressure.</p><div class="cards"><article><small>PUZZLES SOLVED</small><h1>${data.solved}</h1><button id="start">Train tactics</button></article><article><small>QUICK PLAY</small><h2>Practice with a bot</h2><button id="play">Choose opponent</button></article></div>`;if(tab==='Home'){$('#start').onclick=()=>{tab='Puzzles';render()};$('#play').onclick=()=>{tab='Play';render()}}if(['Play','Puzzles','Openings'].includes(tab)){c.innerHTML=`<div class="workspace"><div><div id="board"></div><p id="status"></p></div><article id="panel"></article></div>`;board();panel()}if(tab==='Stats')c.innerHTML=`<article>Accuracy: ${Math.round(100*data.solved/Math.max(1,data.attempts))}% · Solved: ${data.solved} · Difficulty: ${data.rating}</article><button id="export">Export JSON</button><input id="import" type="file" accept="application/json">`;if(tab==='Stats'){$('#export').onclick=()=>download(JSON.stringify(data),'endgame.json');$('#import').onchange=async e=>{try{let d=JSON.parse(await e.target.files[0].text());if(!Array.isArray(d.history)||!Number.isFinite(d.rating))throw Error();data=d;save();render()}catch{alert('Invalid backup')}}}if(tab==='Review'){c.innerHTML='<h2>Game history</h2>';data.history.forEach((p,i)=>{let b=document.createElement('button');b.textContent=`Download game ${i+1}`;b.onclick=()=>download(p,'game.pgn');c.append(b)})}}
function download(s,n){let a=document.createElement('a');a.href=URL.createObjectURL(new Blob([s]));a.download=n;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)}
function board(){if(!$('#board'))return;let files=flip?'hgfedcba':'abcdefgh',ranks=flip?'12345678':'87654321';$('#board').innerHTML='';for(let r of ranks)for(let f of files){let sq=f+r,p=game.get(sq),b=document.createElement('button');b.className='square '+((Number(r)+f.charCodeAt(0))%2?'dark':'light')+(selected===sq?' selected':'');b.dataset.sq=sq;b.setAttribute('aria-label',sq);if(p){b.textContent=glyph[p.type];b.classList.add(p.color==='w'?'whitepiece':'blackpiece')}b.onpointerdown=e=>{b.setPointerCapture(e.pointerId);b.dataset.x=e.clientX;b.dataset.y=e.clientY};b.onpointerup=e=>{let target=document.elementFromPoint(e.clientX,e.clientY)?.closest('[data-sq]')?.dataset.sq;if(target&&target!==sq&&Math.hypot(e.clientX-Number(b.dataset.x),e.clientY-Number(b.dataset.y))>10){selected=sq;move(target)}else move(sq)};$('#board').append(b)}$('#status').textContent=message||`${game.turn()==='w'?'White':'Black'} to move`}
function apply(uci){return game.move({from:uci.slice(0,2),to:uci.slice(2,4),promotion:uci[4]||'q'})}function move(sq){if(waiting||!mode)return;if(game.get(sq)?.color===game.turn()){selected=sq;board();return}if(!selected)return;let u=selected+sq;let legal=game.moves({verbose:true}).find(m=>m.from===selected&&m.to===sq);selected=null;if(!legal){board();return}if(legal.promotion)u+='q';if(mode==='puzzle'){if(u!==puzzle.moves[step]){message='Try again — look for a forcing move.';if(!puzzle.failed){puzzle.failed=true;data.attempts++;data.rating=Math.max(600,data.rating-15);data.missed.push(puzzle.id);save()}board();return}apply(u);step++;if(step<puzzle.moves.length)apply(puzzle.moves[step++]);if(step>=puzzle.moves.length){message='Solved!';if(!puzzle.failed){data.solved++;data.attempts++;data.rating=Math.min(2400,data.rating+12);save()}mode=''}else message='Good move. Keep going.';board();return}if(mode==='opening'){if(legal.san!==line.moves[step]){message='Try '+line.moves[step]+': '+line.idea;board();return}game.move(legal.san);step++;if(step<line.moves.length)game.move(line.moves[step++]);message=step>=line.moves.length?'Line complete':line.idea;board();return}apply(u);message='';board();if(game.isGameOver())finish();else reply()}
async function load(){if(all.length)return;let names=await fetch(base+'puzzles/index.json').then(r=>r.json());for(let n of names)all.push(...await fetch(base+'puzzles/'+n).then(r=>r.json()))}async function next(){try{await load();let theme=$('#theme').value;let pool=all.filter(p=>(!theme||p.themes.includes(theme))&&Math.abs(p.rating-data.rating)<350);if(!pool.length)throw Error('No matching puzzles');puzzle={...pool[Math.floor(Math.random()*pool.length)]};game=new Chess(puzzle.fen);apply(puzzle.moves[0]);step=1;flip=game.turn()==='b';mode='puzzle';message='Find the best move';board()}catch(e){message='Puzzle bundle unavailable. Run the puzzle build script. '+e.message;board()}}
async function engine(){if(worker)return worker;let entry=await fetch(base+'engine/entry.json').then(r=>r.json());worker=new Worker(base+'engine/'+entry);worker.postMessage('uci');return worker}async function search(fen,depth,elo){let w=await engine();return new Promise((resolve,reject)=>{let timer=setTimeout(()=>{w.terminate();worker=null;reject(Error('Engine timeout'))},30000);let score=0;w.onmessage=e=>{for(let l of String(e.data).split('\n')){let s=l.match(/score cp (-?\d+)/);if(s)score=Number(s[1]);if(l.startsWith('bestmove')){clearTimeout(timer);resolve({move:l.split(' ')[1],score})}}};w.postMessage('setoption name UCI_LimitStrength value '+(elo>=1320));if(elo>=1320)w.postMessage('setoption name UCI_Elo value '+elo);w.postMessage('position fen '+fen);w.postMessage('go depth '+depth)})}let strength=800;async function reply(){waiting=true;let token=generation;try{let moves=game.moves({verbose:true});let probability=strength<600?.65:strength<1200?.27:0;let u;if(Math.random()<probability){let m=moves[Math.floor(Math.random()*moves.length)];u=m.from+m.to+(m.promotion||'')}else u=(await search(game.fen(),strength<600?2:strength<1200?5:12,strength)).move;await new Promise(r=>setTimeout(r,450+Math.random()*650));if(token!==generation)return;apply(u);message=game.inCheck()?'You are in check. Look for safe replies.':'Look for checks, captures and threats.';if(game.isGameOver())finish()}catch(e){message='Engine unavailable: '+e.message}finally{waiting=false;board()}}function finish(){data.history.push(game.pgn());save();message='Game over — '+(game.isCheckmate()?'checkmate':'draw');mode='';board()}
const lines=[['Italian Game','C50','e4 e5 Nf3 Nc6 Bc4','Develop toward the center and pressure f7.'],['Ruy Lopez','C60','e4 e5 Nf3 Nc6 Bb5','Pressure the knight defending e5.'],['London','D02','d4 d5 Nf3 Nf6 Bf4','Develop the bishop outside the pawn chain.'],['Queen’s Gambit','D06','d4 d5 c4','Challenge the central pawn.'],['King’s Gambit','C30','e4 e5 f4','Offer a pawn for rapid development.'],['Scotch','C45','e4 e5 Nf3 Nc6 d4','Open the center early.'],['Vienna','C25','e4 e5 Nc3','Support central expansion.'],['English','A10','c4','Control d5 from the flank.'],['Sicilian Najdorf','B90','e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 Nc3 a6','Prevent Nb5 and prepare queenside play.'],['French','C00','e4 e6 d4 d5','Challenge e4 with a solid pawn chain.'],['Caro-Kann','B10','e4 c6 d4 d5','Support d5 without blocking the bishop.'],['Scandinavian','B01','e4 d5','Challenge the center immediately.'],['Pirc','B07','e4 d6 d4 Nf6 Nc3 g6','Attack the broad center later.'],['Slav','D10','d4 d5 c4 c6','Support d5.'],['King’s Indian','E60','d4 Nf6 c4 g6 Nc3 Bg7','Fianchetto and prepare a central break.'],['Nimzo-Indian','E20','d4 Nf6 c4 e6 Nc3 Bb4','Pin the knight and control e4.']].map(([name,eco,moves,idea])=>({name,eco,moves:moves.split(' '),idea}));let line;
function panel(){let p=$('#panel');if(tab==='Play'){p.innerHTML=`<h2>Practice opponent</h2><select id="bot">${bots.map((b,i)=>`<option value="${b}">${['Pip','Scout','Milo','Atlas','Sage','Vesper'][i]} · ${b}</option>`).join('')}</select><select id="color"><option value="w">White</option><option value="b">Black</option></select><label>Difficulty adjustment<input id="fine" type="range" min="-150" max="150" value="0"></label><button id="new">New game</button><button id="hint">Hint</button><p>Coach: look for forcing moves before committing.</p>`;$('#new').onclick=()=>{if(waiting)return;generation++;game=new Chess();mode='bot';bot=Number($('#bot').value);strength=bot+Number($('#fine').value)+Math.round(Math.random()*240-120);flip=$('#color').value==='b';message='';board();if(flip)reply()};$('#hint').onclick=async()=>{if(waiting||mode!=='bot')return;waiting=true;try{let r=await search(game.fen(),10,2000);message='Consider '+r.move.slice(0,2)+' to '+r.move.slice(2,4)}catch(e){message=e.message}finally{waiting=false;board()}}}if(tab==='Puzzles'){p.innerHTML='<h2>Tactics</h2><select id="theme"><option value="">All themes</option>'+['fork','pin','skewer','backRankMate','mateIn1','mateIn2','mateIn3','discoveredAttack','deflection'].map(x=>`<option>${x}</option>`).join('')+'</select><button id="next">New puzzle</button><button id="hint">Hint</button><button id="solution">Show solution</button>';$('#next').onclick=next;$('#hint').onclick=()=>{if(mode==='puzzle'){message='Look at '+puzzle.moves[step].slice(0,2);board()}};$('#solution').onclick=()=>{if(mode==='puzzle'){while(step<puzzle.moves.length)apply(puzzle.moves[step++]);mode='';message='Solution shown';board()}}}if(tab==='Openings'){p.innerHTML='<h2>Opening library</h2><select id="line">'+lines.map((l,i)=>`<option value="${i}">${l.name} · ${l.eco}</option>`).join('')+'</select><button id="study">Study next move</button><button id="drill">Start drill</button>';$('#study').onclick=()=>{let l=lines[Number($('#line').value)];if(line!==l||mode!=='study'||step>=l.moves.length){line=l;game=new Chess();step=0;mode='study';flip=false}game.move(line.moves[step++]);message=line.idea;board()};$('#drill').onclick=()=>{line=lines[Number($('#line').value)];game=new Chess();step=0;mode='opening';flip=false;message=line.idea;board()}}}render();if('serviceWorker'in navigator)navigator.serviceWorker.register(base+'sw.js');

```

## `src/style.css`

```css
*{box-sizing:border-box}body{margin:0;background:#171a1d;color:#e8e7e2;font:16px system-ui,sans-serif}#app{display:flex;min-height:100vh}aside{width:220px;padding:28px 18px;border-right:1px solid #30353a}aside h2{font-size:21px}aside span,small{color:#8e999c;font-size:11px;letter-spacing:1px}nav{display:grid;gap:8px}button,select,input{font:inherit}button,select{background:#292f33;color:inherit;border:1px solid #3b4448;border-radius:9px;padding:12px;cursor:pointer}button.active{background:#344a43;color:#a8e1c6}main{padding:40px;flex:1;min-width:0;max-width:1200px}h1{font-size:36px;margin:10px 0 25px}article{background:#202529;border:1px solid #30383c;border-radius:16px;padding:22px;display:grid;gap:12px;align-content:start}article h2{margin:0}.cards,.workspace{display:grid;grid-template-columns:1fr 1fr;gap:24px}.workspace{grid-template-columns:minmax(0,560px) minmax(180px,1fr)}#board{display:grid;grid-template-columns:repeat(8,1fr);aspect-ratio:1;overflow:hidden;border-radius:10px}.square{padding:0;border:0;border-radius:0;aspect-ratio:1;font-size:clamp(24px,5vw,55px);line-height:1;touch-action:none;user-select:none}.light{background:#c8c0ad}.dark{background:#65767b}.whitepiece{color:#fff7e7;text-shadow:0 1px 2px #222}.blackpiece{color:#20272b}.selected{box-shadow:inset 0 0 0 4px #83c7a8}#status{min-height:48px;color:#a8e1c6}label{display:grid;gap:8px}@media(max-width:750px){#app{display:block}aside{position:fixed;bottom:0;width:100%;background:#202529;z-index:2;padding:8px 4px max(8px,env(safe-area-inset-bottom));border:0}aside h2{display:none}nav{display:flex;justify-content:space-around;gap:2px}nav button{font-size:11px;padding:9px 5px;border:0}main{padding:20px 14px 90px}.workspace,.cards{grid-template-columns:1fr}.square{font-size:clamp(28px,9vw,55px)}}

```

## `scripts/engine.mjs`

```mjs
import fs from 'node:fs';import path from 'node:path';
const root='node_modules/stockfish';
const dirs=[path.join(root,'src'),path.join(root,'bin'),root];
const dir=dirs.find(d=>fs.existsSync(d)&&fs.readdirSync(d).some(x=>/lite-single.*\.js$/.test(x)));
if(!dir)throw Error('Stockfish lite single worker not found');
const files=fs.readdirSync(dir),js=files.find(x=>/lite-single.*\.js$/.test(x));
fs.mkdirSync('public/engine',{recursive:true});
for(const f of files.filter(x=>x.startsWith(js.slice(0,-3))))fs.copyFileSync(path.join(dir,f),path.join('public/engine',f));
fs.writeFileSync('public/engine/entry.json',JSON.stringify(js));

```

## `scripts/puzzles.py`

```py
# Stream the CC0 database; stratified reservoir sampling bounds memory.
import csv, subprocess, random, json, pathlib, urllib.request, collections
p=pathlib.Path('lichess_db_puzzle.csv.zst')
if not p.exists(): urllib.request.urlretrieve('https://database.lichess.org/lichess_db_puzzle.csv.zst',p)
r=random.Random(42); buckets=collections.defaultdict(list); counts=collections.Counter()
proc=subprocess.Popen(['zstd','-dc',str(p)],stdout=subprocess.PIPE,text=True)
for row in csv.DictReader(proc.stdout):
 rating=int(row['Rating']);
 if not 600<=rating<=2400: continue
 key=min(8,(rating-600)//200); counts[key]+=1; b=buckets[key]; item=dict(id=row['PuzzleId'],fen=row['FEN'],moves=row['Moves'].split(),rating=rating,themes=row['Themes'].split())
 if len(b)<3334:b.append(item)
 else:
  i=r.randrange(counts[key]);
  if i<len(b):b[i]=item
if proc.wait():raise RuntimeError('decompression failed')
items=[x for b in buckets.values() for x in b];r.shuffle(items);out=pathlib.Path('public/puzzles');out.mkdir(parents=True,exist_ok=True); names=[]
for i in range(0,len(items),500):
 name=f'{i//500}.json';(out/name).write_text(json.dumps(items[i:i+500],separators=(',',':')));names.append(name)
(out/'index.json').write_text(json.dumps(names));print(len(items))

```

## `public/sw.js`

```js
const CACHE='endgame-v1';self.addEventListener('install',e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(['./','./manifest.webmanifest','./icon.svg']))));self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));self.addEventListener('fetch',e=>{if(e.request.method!=='GET'||new URL(e.request.url).origin!==location.origin)return;e.respondWith(caches.match(e.request).then(hit=>hit||fetch(e.request).then(r=>{if(r.ok){let copy=r.clone();caches.open(CACHE).then(c=>c.put(e.request,copy))}return r}))) });

```

## `public/icon.svg`

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 192 192"><rect width="192" height="192" rx="40" fill="#171a1d"/><path d="M48 145h96v-15H48zm15-24h66L110 88l18-25-35-24-30 36 22 8-22 38" fill="#83c7a8"/></svg>

```

## `public/manifest.webmanifest`

```webmanifest
{"name":"Endgame Chess","short_name":"Endgame","start_url":"./","display":"standalone","background_color":"#171a1d","theme_color":"#171a1d","icons":[{"src":"icon.svg","sizes":"any","type":"image/svg+xml"}]}

```

## `.github/workflows/deploy.yml`

```yml
name: Deploy Endgame
on:
  workflow_dispatch:
  push:
    branches: [main]
permissions:
  contents: read
  pages: write
  id-token: write
concurrency:
  group: pages
  cancel-in-progress: false
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: 22
      - run: npm install
      - run: sudo apt-get update && sudo apt-get install -y zstd
      - run: python3 scripts/puzzles.py
      - run: npm run build
      - uses: actions/upload-pages-artifact@v3
        with:
          path: dist
  deploy:
    needs: build
    runs-on: ubuntu-latest
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - uses: actions/deploy-pages@v4
        id: deployment

```


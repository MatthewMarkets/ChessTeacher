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

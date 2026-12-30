from pathlib import Path
import json,random,hashlib
from collections import defaultdict
from PIL import Image
def read(p):
    p=Path(p)
    for line in p.read_text().splitlines():
        r=json.loads(line)
        r['image']=str((p.parent/r['image']).resolve())
        yield r
def write(name,rows):
    Path('bench/'+name+'.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows))
def group(rows):
    g=defaultdict(list)
    for r in rows:g[r['image']].append(r)
    return list(g.values())
def digest(path):
    im=Image.open(path).convert('RGB')
    return hashlib.sha256(im.tobytes()).hexdigest()
if __name__=='__main__':
    rng=random.Random(1228)
    test=list(read('data/test.jsonl'))
    screens=group(read('synthetic/test.jsonl'))
    rng.shuffle(screens)
    for s in screens: rng.shuffle(s)
    test+=[s[i] for i in range(10) for s in screens if i<len(s)][:40]
    write('heldout',test)
    write('tasks',[{k:r[k] for k in ('id','image','task')} for r in test])
    samples=group(read('synthetic/train.jsonl'))
    rng.shuffle(samples)
    val=[rng.choice(s) for s in samples[:12]]
    train=[r for s in samples[12:] for r in s]
    if Path('data/train.jsonl').exists(): train+=list(read('data/train.jsonl'))
    rng.shuffle(train)
    write('train',train)
    write('val',val)
    allids=set()
    imgs=set()
    for rows in [train,val,test]:
        unique={digest(s[0]['image']) for s in group(rows)}
        assert not unique & imgs
        imgs.update(unique)
        for r in rows:
            assert r['id'] not in allids
            allids.add(r['id'])
            a,b,c,d=r['box']
            assert 0<=a<c<=1 and 0<=b<d<=1
        print(len(rows),'tasks',len(unique),'unique images')

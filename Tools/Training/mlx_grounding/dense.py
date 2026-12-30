from split import read, write, group, digest
from pathlib import Path
import json,random
rng=random.Random(712)
screens=group(read('dense/train.jsonl'))
rng.shuffle(screens)
val=[rng.choice(s) for s in screens[:12]]
train=[r for s in screens[12:] for r in s]
exclude={r['task'].casefold() for r in read('challenge/test.jsonl')}
train=[r for r in train if r['task'].casefold() not in exclude]
rng.shuffle(train)
test=list(read('dense/test.jsonl'))
def hashes(rows):return {digest(s[0]['image']) for s in group(rows)}
a,b,c=map(hashes,[train,val,test])
assert not (a&b or b&c or a&c)
assert len(test)>=32 and len(train)>180
assert not (a|b|c)&hashes(list(read('bench/heldout.jsonl'))+list(read('bench/extra-labels.jsonl'))+list(read('bench/train.jsonl')))
for name,rows in [('dense-train',train),('dense-val',val),('final-labels',test)]:
    assert len(rows)==len({r['id'] for r in rows})
    for r in rows:
        x,y,u,v=r['box']
        assert 0<=x<u<=1 and 0<=y<v<=1
    write(name,rows)
    print(name,len(rows),len(group(rows)))
write('final',[{k:r[k] for k in ('id','image','task')} for r in test])

from split import read, write, digest
from pathlib import Path
import json
rows=list(read('challenge/test.jsonl'))
assert len(rows)==len(set(r['id'] for r in rows))==40
known=set()
for s in ['train','val','heldout']:
    known.update(r['image'] for r in map(json.loads,Path(f'bench/{s}.jsonl').read_text().splitlines()))
assert not {digest(i) for i in known} & {digest(r['image']) for r in rows}
write('extra-labels',rows)
write('extra',[{k:r[k] for k in ('id','image','task')} for r in rows])

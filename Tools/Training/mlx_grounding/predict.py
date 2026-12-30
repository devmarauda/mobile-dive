"""Run a local Sico-GUI checkpoint on a sealed task-only JSONL."""
import argparse, hashlib, json, os, re, time
from pathlib import Path
os.environ['HF_HUB_OFFLINE']='1'
from PIL import Image
import mlx.core as mx
from mlx_vlm import load,generate
from mlx_vlm.generate.ar import batch_generate
from prompt import prompt

def parse(text):
    if '<tool_call>' not in text: return None
    try:
        action=json.JSONDecoder().raw_decode(text.split('<tool_call>',1)[1].strip())[0]
        if action.get('action_type')!='click': return None
        pair=action['coordinate']
        if isinstance(pair,list) and len(pair)==2 and all(type(v) in (int,float) and 0<=v<=1000 for v in pair):
            return [v/1000 for v in pair]
    except (ValueError,TypeError,AttributeError,KeyError): pass
    return None

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--model',type=Path,required=True)
    parser.add_argument('--tasks',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--batch',type=int,default=1)
    parser.add_argument('--limit',type=int)
    parser.add_argument('--adapter')
    args=parser.parse_args()
    rows=[json.loads(s) for s in args.tasks.read_text().splitlines()][:args.limit]
    print('tasks digest',hashlib.sha256(args.tasks.read_bytes()).hexdigest(),flush=True)
    then=time.perf_counter()
    model,processor=load(str(args.model.resolve()),adapter_path=args.adapter)
    print('loaded',args.model,'in',round(time.perf_counter()-then,2),'s',mx.device_info()['device_name'],flush=True)
    print('picture at',processor.tokenizer.encode(prompt('Tap 5')).index(248056),flush=True)
    t0=time.perf_counter()
    with args.out.open('w') as f:
        for i in range(0,len(rows),args.batch):
            batch=rows[i:i+args.batch]
            images=[]
            for r in batch:
                with Image.open(args.tasks.parent/r['image']) as src:
                    images.append(src.convert('RGB').resize((576,1280),Image.Resampling.BICUBIC))
            prompts=[prompt(r['task']) for r in batch]
            start=time.perf_counter()
            if len(batch)==1:
                result=generate(model,processor,prompts[0],image=images[0],temperature=0,max_tokens=96,verbose=False,eos_tokens=[248059])
                answers=[result.text]
            else:
                result=batch_generate(model,processor,prompts=prompts,images=images,max_tokens=96,stop_tokens={248059},compute_logprobs=False,prefill_batch_size=len(batch),completion_batch_size=len(batch))
                answers=result.texts
            mx.synchronize()
            elapsed=time.perf_counter()-start
            for row,answer in zip(batch,answers,strict=True):
                data=dict(id=row['id'],point=parse(answer),seconds=elapsed/len(batch),batch=len(batch))
                if 'synthetic' in Path(row['image']).parts: data['raw']=answer
                f.write(json.dumps(data,ensure_ascii=False)+'\n')
                f.flush()
                print(data['id'],data['point'],round(data['seconds'],3),len(answer),'chars',flush=True)
    print('inference wall',time.perf_counter()-t0,'peak MLX bytes',mx.get_peak_memory(),flush=True)

if __name__=='__main__': main()

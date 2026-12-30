"""Train a small grounded tap adapter. Run from the experiment root."""
import argparse,json,time,shutil
from pathlib import Path
from PIL import Image
import mlx.core as mx, mlx.nn as nn, mlx.optimizers as optim
from mlx.utils import tree_flatten
from mlx_vlm import load
from mlx_vlm.utils import prepare_inputs
from mlx_vlm.trainer.peft.lora_layers import LoRALinear
from prompt import prompt

ap=argparse.ArgumentParser()
ap.add_argument('--steps',type=int,default=360)
ap.add_argument('--lr',type=float,default=0.00008)
ap.add_argument('--name',default='tuned')
ap.add_argument('--interval',type=int,default=60)
ap.add_argument('--dense',action='store_true')
ap.add_argument('--smoke',action='store_true')
args=ap.parse_args()
mx.random.seed(1228)
base=Path('candidate/base')
out=base.parent/args.name
out.mkdir(exist_ok=True)
adapter=out.parent/(args.name+'-adapter')
adapter.mkdir(exist_ok=True)
model,proc=load(str(base))
model.freeze()
model.train()
if args.dense:
    for block in model.language_model.model.layers[:19]:
        block.eval()
layers={}
blocks=(19,23) if args.dense else (11,15,19,23)
for i in blocks:
    layer=model.language_model.model.layers[i]
    for proj in ('q_proj','v_proj'):
        module=LoRALinear.from_base(getattr(layer.self_attn,proj),r=8,scale=2.0)
        setattr(layer.self_attn,proj,module)
        layers[f'model.language_model.layers.{i}.self_attn.{proj}.weight']=module
params=dict(tree_flatten(model.trainable_parameters()))
assert len(params)==4*len(blocks), list(params)
print('Trainable parameters',sum(p.size for p in params.values()),flush=True)
optimizer=optim.AdamW(learning_rate=args.lr,weight_decay=0.01)
def inputs(row):
    image=Image.open(row['image']).convert('RGB').resize((576,1280),Image.Resampling.BICUBIC)
    x=prepare_inputs(proc,images=[image],prompts=[prompt(row['task'])],image_token_index=248056)
    a,b,c,d=row['box']
    body={'action_type':'click','coordinate':[round(500*(a+c)),round(500*(b+d))]}
    target=row['task'].strip().rstrip('.')+'.</summary>\n<tool_call>'+json.dumps(body,separators=(',',':'))+'</tool_call><|im_end|>'
    tok=mx.array([proc.tokenizer.encode(target,add_special_tokens=False)])
    ids=mx.concatenate([x['input_ids'],tok[:,:-1]],axis=1)
    assert x['image_grid_thw'].tolist()==[[1,80,36]]
    if args.dense:
        # Supervise just the two numbers and closing syntax. The preceding
        # assistant text is context, never rewarded for echoing the request.
        suffix=target.split('"coordinate":[',1)[1]
        length=len(proc.tokenizer.encode(suffix,add_special_tokens=False))
        tok=tok[:,-length:]
    return ids,x['pixel_values'],x['image_grid_thw'],tok
def loss(model,ids,pixels,grid,target):
    logits=model(ids,pixels,image_grid_thw=grid,logits_to_keep=target.shape[1]).logits
    return nn.losses.cross_entropy(logits.astype(mx.float32),target,reduction='mean')
grad=nn.value_and_grad(model,loss)
def rows(split):
    return [json.loads(line) for line in Path(f'bench/{split}.jsonl').read_text().splitlines()]
if args.smoke:
    # Exercise the graph with a blank synthetic image, never train on test pixels.
    Image.new('RGB',(576,1280),'white').save(out/'blank.png')
    train=val=[dict(image=str(out/'blank.png'),task='Tap Test',box=[.2,.2,.4,.4])]
else:
    prefix='dense-' if args.dense else ''
    train,val=rows(prefix+'train'),rows(prefix+'val')
    assert args.steps<=len(train)
valid=[inputs(row) for row in val]
def evaluate():
    return sum(loss(model,*x).item() for x in valid)/len(valid)
start=time.monotonic()
def log(**fields):
    print(json.dumps(dict(elapsed=round(time.monotonic()-start,2),**fields)),flush=True)
best=float('inf')
log(step=0,val=evaluate())
for step in range(1,args.steps+1):
    l,g=grad(model,*inputs(train[(step-1)%len(train)]))
    g,norm=optim.clip_grad_norm(g,1)
    optimizer.update(model,g)
    mx.eval(model.trainable_parameters(),optimizer.state,l,norm)
    assert 0<=l.item()<100 and norm.item()<1e8
    log(step=step,train=l.item(),grad=norm.item(),gpu_gb=mx.get_peak_memory()/1e9)
    if step%args.interval==0 or step==args.steps:
        v=evaluate()
        log(step=step,val=v)
        if v<best:
            best=v
            mx.save_safetensors(str(adapter/'adapter.safetensors'),dict(tree_flatten(model.trainable_parameters())))
            (out/'metrics.json').write_text(json.dumps(dict(step=step,val=v,config=vars(args))))
if not args.smoke:
    model.load_weights(str(adapter/'adapter.safetensors'),strict=False)
    original=mx.load(str(base/'model.safetensors'))
    for name,module in layers.items():
        assert mx.array_equal(original[name],module.linear.weight).item()
        original[name]=module.fuse().weight
    for f in base.iterdir():
        if f.suffix in ('.json','.jinja'):shutil.copy(f,out/f.name)
    mx.save_safetensors(str(out/'model.safetensors'),original,metadata={'format':'pt'})
    print('Saved',out,flush=True)

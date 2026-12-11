"""Small trainable Kazakh–Russian GRU encoder-decoder. Install ML extras first."""
import argparse,json,random,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; DATA=ROOT/'data'/'nmt'; MODEL=ROOT/'models'/'student.pt'
def read(split):
 a=(DATA/(split+'.kaz')).read_text(encoding='utf-8-sig').splitlines();b=(DATA/(split+'.ru')).read_text(encoding='utf-8-sig').splitlines()
 if len(a)!=len(b) or not a or any(not x.strip() or not y.strip() for x,y in zip(a,b)):raise ValueError('Parallel data mismatch or empty line: '+split)
 return list(zip(a,b))
def tokenize(s):
 import re
 return re.findall(r'[^\W_]+|[^\w\s]',s.lower())
def vocab(lines):return {w:i for i,w in enumerate(['<pad>','<bos>','<eos>','<unk>']+sorted(set(w for s in lines for w in tokenize(s))))}
def encode(s,v):return [1]+[v.get(w,3) for w in tokenize(s)]+[2]
def make(sv,tv):
 import torch
 from torch import nn
 class Model(nn.Module):
  def __init__(self):
   super().__init__();self.se=nn.Embedding(len(sv),64,padding_idx=0);self.te=nn.Embedding(len(tv),64,padding_idx=0);self.enc=nn.GRU(64,128,batch_first=True);self.dec=nn.GRU(64,128,batch_first=True);self.out=nn.Linear(128,len(tv))
  def forward(self,s,t):
   _,h=self.enc(self.se(s));y,_=self.dec(self.te(t),h);return self.out(y)
  def infer(self,s):
   _,h=self.enc(self.se(s));x=torch.tensor([[1]]);out=[]
   for _ in range(40):
    y,h=self.dec(self.te(x),h);i=int(self.out(y)[0,-1].argmax());
    if i==2:break
    out.append(i);x=torch.tensor([[i]])
   inv={i:w for w,i in tv.items()};return ' '.join(inv[i] for i in out if i>2)
 return Model()
def tensor(s,v):
 import torch
 return torch.tensor([encode(s,v)])
def train(epochs):
 import torch
 torch.manual_seed(42);random.seed(42);torch.set_num_threads(2);train=read('train');dev=read('dev');sv=vocab(x for x,y in train);tv=vocab(y for x,y in train);model=make(sv,tv);opt=torch.optim.Adam(model.parameters(),lr=.003);loss_fn=torch.nn.CrossEntropyLoss();history=[]
 for ep in range(epochs):
  random.shuffle(train);model.train();losses=[]
  for x,y in train:
   a,b=tensor(x,sv),tensor(y,tv);opt.zero_grad();loss=loss_fn(model(a,b[:,:-1]).reshape(-1,len(tv)),b[:,1:].reshape(-1));loss.backward();opt.step();losses.append(float(loss.detach()))
  model.eval()
  with torch.no_grad():vl=[float(loss_fn(model(tensor(x,sv),tensor(y,tv)[:,:-1]).reshape(-1,len(tv)),tensor(y,tv)[:,1:].reshape(-1))) for x,y in dev]
  history.append({'epoch':ep+1,'train_loss':sum(losses)/len(losses),'validation_loss':sum(vl)/len(vl)});print(history[-1])
 MODEL.parent.mkdir(exist_ok=True);torch.save({'weights':model.state_dict(),'sv':sv,'tv':tv},MODEL);(MODEL.parent/'history.json').write_text(json.dumps(history,indent=2));
 # Standalone SVG chart of actual training losses.
 mx=max(max(h['train_loss'],h['validation_loss']) for h in history) or 1
 points=lambda k:' '.join(f'{45+i*500/max(1,len(history)-1)},{220-h[k]*180/mx}' for i,h in enumerate(history))
 (MODEL.parent/'loss.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="600" height="260"><rect width="600" height="260" fill="white"/><path d="M45 25V220H550" stroke="black" fill="none"/><polyline points="{points("train_loss")}" fill="none" stroke="green" stroke-width="2"/><polyline points="{points("validation_loss")}" fill="none" stroke="brown" stroke-width="2"/><text x="45" y="245">Epochs · green: train · brown: validation</text></svg>')
def load():
 import torch
 d=torch.load(MODEL,map_location='cpu',weights_only=True);m=make(d['sv'],d['tv']);m.load_state_dict(d['weights']);m.eval();return m,d['sv']
def evaluate():
 from sacrebleu import corpus_bleu
 import torch
 model,sv=load();pairs=read('test')
 with torch.no_grad():pred=[model.infer(tensor(x,sv)) for x,y in pairs]
 result={'BLEU':corpus_bleu(pred,[[y for x,y in pairs]]).score,'rows':[{'source':x,'reference':y,'prediction':p} for (x,y),p in zip(pairs,pred)]};(MODEL.parent/'bleu.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['train','evaluate','infer']);p.add_argument('text',nargs='?');p.add_argument('--epochs',type=int,default=10);a=p.parse_args()
 if a.mode=='train':train(a.epochs)
 elif a.mode=='evaluate':evaluate()
 else:
  import torch
  m,v=load()
  with torch.no_grad():print(m.infer(tensor(a.text or '',v)))

import re, math, json, os, urllib.request, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def tokens(s): return re.findall(r'[^\W_]+',s.casefold())
def sentences(s):
 s=re.sub(r'\b(т\.б|т\.с\.с|т\.д|т\.п|Mr|Dr|ж|г)\.',lambda m:m.group().replace('.','\uE000'),s,flags=re.I)
 s=re.sub(r'\b([A-ZА-ЯӘІҢҒҮҰҚӨҺ])\.(?=\s+[A-ZА-ЯӘІҢҒҮҰҚӨҺ])',r'\1\uE000' if False else lambda m:m.group().replace('.','\uE000'),s)
 return [x.replace('\uE000','.').strip() for x in re.split(r'(?<=[.!?])\s+|\n+',s) if tokens(x)]
def rouge(a,b):
 a,b=tokens(a),tokens(b); row=[0]*(len(b)+1)
 for x in a:
  prev=row; row=[0]
  for j,y in enumerate(b,1): row.append(prev[j-1]+1 if x==y else max(prev[j],row[-1]))
 return 2*row[-1]/(len(a)+len(b)) if a or b else 0

def numbers(s): return list(dict.fromkeys(re.findall(r'\d+(?:[.,]\d+)?',s)))
def rank(text,limit=40,keep=False):
 ss=sentences(text); n=len(ss)
 if not n:return '',[]
 if n>600: raise ValueError('Maximum 600 sentences')
 ts=[tokens(s) for s in ss]; sets=list(map(set,ts)); w=[[0.]*n for _ in ss]
 for i in range(n):
  for j in range(i): w[i][j]=w[j][i]=len(sets[i]&sets[j])/(math.log1p(len(ts[i]))+math.log1p(len(ts[j])))
 sums=list(map(sum,w)); scores=[1/n]*n
 for _ in range(50):
  base=(.15+.85*sum(scores[j] for j in range(n) if not sums[j]))/n
  scores=[base+.85*sum(scores[j]*w[j][i]/sums[j] for j in range(n) if sums[j]) for i in range(n)]
 order=sorted(range(n),key=lambda i:(bool(numbers(ss[i])) if keep else False,scores[i]),reverse=True); chosen=[]
 for i in order:
  if len(ts[i])<=limit:chosen.append(i);limit-=len(ts[i])
 return ' '.join(ss[i] for i in sorted(chosen)),[ss[i] for i in sorted(chosen)]
def request(url,body,headers=None):
 req=urllib.request.Request(url,data=json.dumps(body).encode(),headers={'Content-Type':'application/json',**(headers or {})})
 with urllib.request.urlopen(req,timeout=120) as r:return json.load(r)
def ollama(prompt,model=None):return request('http://127.0.0.1:11434/api/generate',{'model':model or os.getenv('KAZLLM_MODEL','kazllm'),'prompt':prompt,'stream':False,'options':{'temperature':0}})['response']
def grok(prompt):
 key=os.getenv('XAI_API_KEY'); model=os.getenv('XAI_MODEL')
 if not key or not model:raise ValueError('XAI_API_KEY and XAI_MODEL required')
 return request('https://api.x.ai/v1/chat/completions',{'model':model,'messages':[{'role':'system','content':'You are a language tutor. Explain accurately, concisely, without inventing facts.'},{'role':'user','content':prompt}]},{'Authorization':'Bearer '+key})['choices'][0]['message']['content']
def summarize(text,limit=40,keep=True,method='textrank',reference='',facts=None):
 start=time.perf_counter(); limit=max(1,min(300,int(limit))); result,picked=rank(text,limit,keep); note=''; actual=method
 if method not in ('textrank','kazllm','hybrid','sections','multi'): raise ValueError('Unknown summarization method')
 if method!='textrank':
  try:
   prompt=f'Summarize in the original language in at most {limit} words. Preserve facts and numbers. Only output summary.\n'
   source=result if method=='hybrid' else text
   if method in ('sections','multi'): source='\n'.join(ollama(prompt+p) for p in text.split('\n\n') if p.strip())
   result=ollama(prompt+source)
  except Exception: actual='textrank';note='KazLLM unavailable; TextRank fallback.'
 a,b=numbers(text),numbers(result); count=len(tokens(result))
 return dict(summary=result,picked=picked,method=actual,note=note,words=count,source_words=len(tokens(text)),over_limit=count>limit,rouge=rouge(reference,result) if reference else None,kept=[x for x in a if x in b],lost=[x for x in a if x not in b],foreign=[x for x in b if x not in a],facts={f:f.casefold() in result.casefold() for f in (facts or [])},ms=round((time.perf_counter()-start)*1000,2))

def distance(a,b):
 d=[list(range(len(b)+1))]+[[i]+[0]*len(b) for i in range(1,len(a)+1)]
 for i in range(1,len(a)+1):
  for j in range(1,len(b)+1):
   d[i][j]=min(d[i-1][j]+1,d[i][j-1]+1,d[i-1][j-1]+(a[i-1]!=b[j-1]))
   if i>1 and j>1 and a[i-1]==b[j-2] and a[i-2]==b[j-1]:d[i][j]=min(d[i][j],d[i-2][j-2]+1)
 return d[-1][-1]
from functools import lru_cache
@lru_cache(maxsize=3)
def dictionary(lang):
 words={w:int(f) for w,f in (line.split() for line in (ROOT/'data'/f'{lang}.txt').read_text(encoding='utf8').splitlines() if line.strip())}; engine=None
 try:
  from symspellpy import SymSpell
  engine=SymSpell(max_dictionary_edit_distance=2);engine.load_dictionary(str(ROOT/'data'/f'{lang}.txt'),0,1)
 except ImportError:pass
 return words,engine

def spell(text,lang='kk'):
 words,engine=dictionary(lang); issues=[]
 for m in re.finditer(r'[^\W\d_]+',text):
  raw=m.group();w=raw.casefold()
  if w in words:continue
  if engine:
   from symspellpy import Verbosity
   candidates=[(s.term,s.distance,s.count) for s in engine.lookup(w,Verbosity.ALL,max_edit_distance=2)]
  else:candidates=[(x,distance(w,x),f) for x,f in words.items() if abs(len(w)-len(x))<=2];candidates=[x for x in candidates if x[1]<=2]
  candidates.sort(key=lambda x:(x[1],-x[2],x[0]));suggestions=[x[0].capitalize() if raw[0].isupper() else x[0] for x in candidates[:3]]
  issues.append(dict(word=raw,start=m.start(),end=m.end(),suggestions=suggestions,status='review',reason='Unknown dictionary form; edit distance 1–2. Names and terms may be correct.'))
 return dict(issues=issues,method='SymSpellPy' if engine else 'Damerau-Levenshtein fallback',original=text)
@lru_cache(maxsize=1)
def translation_model():
 from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
 p=str(ROOT/'models'/'nllb');return AutoTokenizer.from_pretrained(p,local_files_only=True),AutoModelForSeq2SeqLM.from_pretrained(p,local_files_only=True)
def translate(text,source,target):
 if source==target:return text
 codes={'kk':'kaz_Cyrl','ru':'rus_Cyrl','en':'eng_Latn'}; tok,model=translation_model();tok.src_lang=codes[source];inputs=tok(text,return_tensors='pt',truncation=True,max_length=512);out=model.generate(**inputs,forced_bos_token_id=tok.convert_tokens_to_ids(codes[target]),max_new_tokens=512);return tok.batch_decode(out,skip_special_tokens=True)[0]

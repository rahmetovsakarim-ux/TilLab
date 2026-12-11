import json,os,webbrowser,threading
from pathlib import Path
from backend import core,store,practice
ROOT=Path(__file__).resolve().parent
# Read optional local settings, without including any key in browser files.
if (ROOT/'.env').exists():
 for line in (ROOT/'.env').read_text(encoding='utf8').splitlines():
  if '=' in line and not line.startswith('#'):
   k,v=line.split('=',1);os.environ.setdefault(k.strip(),v.strip())
store.init()
def api(action,d):
 lang=d.get('lang','kk');text=d.get('text','')
 if lang not in ('kk','ru','en'):raise ValueError('Invalid language')
 if len(text)>40000:raise ValueError('Maximum 40,000 characters')
 if action=='summary':return core.summarize(text,d.get('limit',40),d.get('keep',True),d.get('method','textrank'),d.get('reference',''),d.get('facts',[]))
 if action=='spell':return core.spell(text,lang)
 if action=='translate':return {'translation':core.translate(text,lang,d['target']),'method':'NLLB local'}
 if action=='lookup':return {'translation':practice.lookup(d['word'],lang,d['target']),'method':'Local glossary'}
 if action=='grok':return {'answer':core.grok(d['prompt'])}
 if action=='context':return {'answer':core.ollama('Correct only spelling and grammar. Preserve names, numbers and meaning. Return corrected text only.\n'+text,os.getenv('GEC_MODEL','gec')),'method':os.getenv('GEC_MODEL','gec')}
 if action=='vocab':return store.vocab()
 if action=='save':store.save(d);return {'ok':True}
 if action=='delete':store.run('DELETE FROM vocab WHERE id=?',(int(d['id']),));return {'ok':True}
 if action=='review':store.review(int(d['id']),d['known']);return {'ok':True}
 if action=='stats':return store.stats()
 if action=='exercise':return practice.generate(lang,d.get('level','A1'),d.get('kind','order'),text,d.get('native','kk'),store.vocab(),store.stats()['errors'])
 if action=='check':
  result=practice.check(d['answer'],d['expected']) if d.get('kind')!='truefalse' else {'correct':d['answer']==d['expected'],'score':100 if d['answer']==d['expected'] else 0,'expected':d['expected']};store.attempt({**d,**result});return result
 if action=='lab13':
  from lab13.evaluation import evaluate
  return evaluate(d.get('models',False))
 if action=='lab14':
  from lab14.evaluation import evaluate
  return evaluate()
 raise ValueError('Unknown action')
def dispatch(action,d):
 try:return api(action,d),200
 except Exception as e:return {'error':str(e)},400
try:
 from flask import Flask,request,jsonify,send_from_directory
 app=Flask(__name__,static_folder=str(ROOT/'frontend'/'static'),static_url_path='/static')
 @app.get('/')
 def index():return send_from_directory(ROOT/'frontend','index.html')
 @app.post('/api/<action>')
 def route(action):
  data,status=dispatch(action,request.get_json(force=True));return jsonify(data),status
except ImportError:app=None
if __name__=='__main__':
 address='http://127.0.0.1:5000';print('TilLab: '+address,flush=True)
 if not os.getenv('NO_BROWSER'):threading.Timer(1,lambda:webbrowser.open(address)).start()
 if app:app.run(host='127.0.0.1',port=5000,threaded=True)
 else:
  from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
  class Handler(SimpleHTTPRequestHandler):
   def __init__(self,*a,**kw):super().__init__(*a,directory=str(ROOT/'frontend'),**kw)
   def do_POST(self):
    try:d=json.loads(self.rfile.read(int(self.headers['Content-Length'])));data,status=dispatch(self.path.removeprefix('/api/'),d)
    except Exception as e:data,status={'error':str(e)},400
    body=json.dumps(data,ensure_ascii=False).encode();self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
  ThreadingHTTPServer(('127.0.0.1',5000),Handler).serve_forever()

import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from app import dispatch
from backend import store
class API(unittest.TestCase):
 def test_workflow(self):
  with tempfile.TemporaryDirectory() as t,patch.object(store,'DB',Path(t)/'db.sqlite3'):
   store.init()
   def call(action,data={}):
    result,status=dispatch(action,data);self.assertEqual(status,200,result);return result
   self.assertEqual(call('stats')['words'],0)
   self.assertEqual(call('summary',{'text':'Мәтін бар.'})['summary'],'Мәтін бар.')
   self.assertEqual(call('lookup',{'word':'кітап','target':'en'})['translation'],'book')
   call('save',{'word':'кітап','lang':'kk','translation':'book'});self.assertEqual(len(call('vocab')),1)
   for lang in ('kk','ru','en'):
    x=call('exercise',{'lang':lang});self.assertTrue(call('check',{'lang':lang,'answer':x['answer'],'expected':x['answer']})['correct'])
   self.assertEqual(sum(x['total'] for x in call('stats')['languages']),3)
   self.assertEqual(dispatch('summary',{'lang':'xx'})[1],400)
if __name__=='__main__':unittest.main()

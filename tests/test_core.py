import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
from backend import core,practice,store
class Core(unittest.TestCase):
 def test_empty(self):self.assertEqual(core.rank(''),('',[]))
 def test_words(self):self.assertEqual(core.tokens('Қазақ тілі, 42!'),['қазақ','тілі','42'])
 def test_abbreviation(self):self.assertEqual(len(core.sentences('А. Байтұрсынұлы жазды. Ол т.б. материал алды.')),2)
 def test_rank(self):
  r=core.summarize('Оқу басталды. 120 студент оқуға келді. Оқу жалғасады.',4,True);self.assertIn('120',r['summary']);self.assertLessEqual(r['words'],4)
 def test_long(self):self.assertLessEqual(core.summarize('Мәтін оқу маңызды. '*150,40)['words'],40)
 def test_rouge(self):self.assertEqual(core.rouge('a b','a b'),1);self.assertAlmostEqual(core.rouge('a b','a c'),.5)
 def test_spell(self):
  x=core.spell('Мен казак тіліндк мәтін жаздм.');self.assertGreaterEqual(len(x['issues']),3);self.assertTrue(all(len(i['suggestions'])<=3 for i in x['issues']));self.assertEqual(x['original'],'Мен казак тіліндк мәтін жаздм.')
 def test_correct(self):self.assertFalse(core.spell('Мен кітап оқимын.')['issues'])
 def test_fallback(self):
  with patch('backend.core.ollama',side_effect=RuntimeError()):self.assertEqual(core.summarize('Мәтін бар.',40,True,'kazllm')['method'],'textrank')
 def test_practice(self):
  for lang in ['kk','ru','en']:
   d=practice.generate(lang);self.assertTrue(practice.check(d['answer'],d['answer'])['correct'])
 def test_store(self):
  with tempfile.TemporaryDirectory() as tmp,patch.object(store,'DB',Path(tmp)/'test.db'):
   store.init();store.save(dict(word='кітап',lang='kk',translation='book'));v=store.vocab()[0];store.review(v['id'],True);store.attempt(dict(lang='kk',correct=True));self.assertEqual(store.stats()['words'],1);self.assertEqual(store.stats()['languages'][0]['correct'],1);self.assertEqual(store.vocab()[0]['repetitions'],1)
if __name__=='__main__':unittest.main()

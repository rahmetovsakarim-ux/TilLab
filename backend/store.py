import sqlite3, datetime
from pathlib import Path
from contextlib import closing
DB=Path(__file__).resolve().parents[1]/'data'/'tillab.sqlite3'
def run(sql,args=(),read=False):
 with closing(sqlite3.connect(DB)) as c:
  c.row_factory=sqlite3.Row
  q=c.execute(sql,args); result=[dict(r) for r in q.fetchall()] if read else q.lastrowid;c.commit();return result
def init():
 run('CREATE TABLE IF NOT EXISTS vocab(id INTEGER PRIMARY KEY, word TEXT, lang TEXT, translation TEXT, example TEXT, repetitions INTEGER DEFAULT 0, due TEXT DEFAULT CURRENT_DATE, UNIQUE(word,lang))')
 run('CREATE TABLE IF NOT EXISTS attempts(id INTEGER PRIMARY KEY, lang TEXT, correct INTEGER, topic TEXT, answer TEXT, expected TEXT, day TEXT DEFAULT CURRENT_DATE)')
def vocab():return run('SELECT * FROM vocab ORDER BY id DESC',read=True)
def save(d):
 run('INSERT INTO vocab(word,lang,translation,example) VALUES(?,?,?,?) ON CONFLICT(word,lang) DO UPDATE SET translation=excluded.translation, example=excluded.example',(d['word'],d['lang'],d['translation'],d.get('example','')))
def review(id,known):
 rows=run('SELECT repetitions FROM vocab WHERE id=?',(id,),True)
 if rows:
  n=rows[0]['repetitions']+1 if known else 0; due=datetime.date.today()+datetime.timedelta(days=min(30,2**min(n,5)) if known else 0);run('UPDATE vocab SET repetitions=?,due=? WHERE id=?',(n,str(due),id))
def attempt(d):run('INSERT INTO attempts(lang,correct,topic,answer,expected) VALUES(?,?,?,?,?)',(d['lang'],int(d['correct']),d.get('topic','practice'),d.get('answer',''),d.get('expected','')))
def stats():return {'languages':run('SELECT lang,COUNT(*) total,SUM(correct) correct FROM attempts GROUP BY lang',read=True),'errors':run('SELECT topic,expected,COUNT(*) total FROM attempts WHERE correct=0 GROUP BY topic,expected ORDER BY total DESC LIMIT 20',read=True),'activity':run('SELECT day,COUNT(*) total FROM attempts GROUP BY day ORDER BY day',read=True),'words':len(vocab()),'due':sum(v['due']<=str(datetime.date.today()) for v in vocab())}

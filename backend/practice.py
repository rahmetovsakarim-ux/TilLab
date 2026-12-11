import random,re
from .core import sentences,tokens
LESSONS={
'kk':[['Мен кітап оқимын.','Мен қазақ тілін үйренемін.','Бүгін күн жылы.','Біз мектепке барамыз.'],['Мен күн сайын жаңа сөздерді қайталаймын.','Досым кітапханадан қызықты кітап алды.','Біз ертең саябаққа бірге барамыз.'],['Тілді жақсы меңгеру үшін күнделікті жаттығу маңызды.','Уақытты дұрыс жоспарласақ, барлық тапсырманы аяқтаймыз.'],['Зерттеу нәтижелері білім беру әдістерін жетілдіруге мүмкіндік береді.'],['Ақпаратты сыни тұрғыдан бағалау адамның дербес шешім қабылдау қабілетін дамытады.']],
'ru':[['Я читаю книгу.','Мы учим русский язык.','Сегодня тепло.','Она идёт домой.'],['Я каждый день повторяю новые слова.','Мой друг взял книгу в библиотеке.'],['Чтобы хорошо выучить язык, нужно регулярно практиковаться.','Если мы правильно спланируем время, то всё успеем.'],['Результаты исследования помогают улучшить методы обучения.'],['Критическая оценка информации способствует развитию самостоятельного мышления.']],
'en':[['I read a book.','We learn English.','It is warm today.','She goes home.'],['I review new words every day.','My friend borrowed a book from the library.'],['Regular practice helps us become more confident speakers.','If we plan our time well, we can finish everything.'],['The research results help educators improve their teaching methods.'],['Critically evaluating information develops the ability to make independent decisions.']]}
LEX=[('кітап','книга','book'),('мектеп','школа','school'),('тіл','язык','language'),('күн','день','day'),('су','вода','water'),('дос','друг','friend'),('үй','дом','home'),('сөз','слово','word'),('қала','город','city'),('білім','знание','knowledge'),('уақыт','время','time'),('мәтін','текст','text'),('кітапхана','библиотека','library'),('саябақ','парк','park'),('жаңа','новый','new'),('оқу','чтение','reading'),('жұмыс','работа','work'),('бүгін','сегодня','today'),('ертең','завтра','tomorrow'),('жылы','тёплый','warm'),('адам','человек','person'),('алма','яблоко','apple'),('жақсы','хороший','good'),('сұрақ','вопрос','question')]
LANG=['kk','ru','en']
def lookup(word,source,target):
 for row in LEX:
  if row[LANG.index(source)].casefold()==word.casefold():return row[LANG.index(target)]
 return None
def generate(lang,level='A1',kind='order',text='',native='kk',saved=None,errors=None):
 ss=sentences(text) or LESSONS[lang][['A1','A2','B1','B2','C1'].index(level)];s=random.choice(ss); words=s.split();bank=words[:];random.shuffle(bank)
 if kind=='translation':
  entries=[(r[LANG.index(lang)],r[LANG.index(native)]) for r in LEX]+[(v['word'],v['translation']) for v in (saved or []) if v['lang']==lang and v['translation']];w,t=random.choice(entries);return {'prompt':w,'answer':t,'options':[],'kind':kind,'mode':'local'}
 if kind=='dictation':return {'prompt':'','answer':s,'options':[],'kind':kind,'mode':'local'}
 if kind=='gap':
  i=random.randrange(len(words));a=words[i];words[i]='____';return {'prompt':' '.join(words),'answer':a,'options':[],'kind':kind,'mode':'local'}
 if kind=='truefalse':
  true=random.choice([True,False]); statement=s if true else s+' '+s;return {'prompt':statement,'answer':'true' if true else 'false','options':['true','false'],'kind':kind,'source':text or ' '.join(ss),'mode':'local'}
 if kind=='main':
  from .core import rank
  a=rank(' '.join(ss),max(len(tokens(s)),40))[0] or s;return {'prompt':'','answer':a,'options':[],'source':' '.join(ss),'kind':kind,'mode':'local'}
 if kind=='review' and errors:
  e=random.choice(errors);return {'prompt':'','answer':e['expected'],'options':[],'kind':'dictation','mode':'local'}
 return {'prompt':'','answer':s,'options':bank,'kind':'order','mode':'local'}
def check(answer,expected):
 a,b=tokens(answer),tokens(expected);n,m=len(a),len(b);d=[[0]*(m+1) for _ in range(n+1)]
 for i in range(n+1):d[i][0]=i
 for j in range(m+1):d[0][j]=j
 for i in range(1,n+1):
  for j in range(1,m+1):d[i][j]=min(d[i-1][j]+1,d[i][j-1]+1,d[i-1][j-1]+(a[i-1]!=b[j-1]))
 from difflib import SequenceMatcher
 changes=[]
 for tag,i,j,k,l in SequenceMatcher(a=a,b=b,autojunk=False).get_opcodes():changes.append({'type':tag,'given':' '.join(a[i:j]),'expected':' '.join(b[k:l])})
 return {'correct':a==b,'score':round(100*(1-d[n][m]/max(n,m,1))), 'expected':expected,'changes':changes}

from backend.core import spell,dictionary
import time,json,re
# Independently authored held-out examples. Each error corresponds to one word.
PAIRS=[('Мен казак тілін үйренемін.','Мен қазақ тілін үйренемін.'),('Бүгін кун жылы.','Бүгін күн жылы.'),('Мен ктап оқимын.','Мен кітап оқимын.'),('Сен мектепке барасын.','Сен мектепке барасың.'),('Мен мәтін жаздм.','Мен мәтін жаздым.'),('Ол жаксы адам.','Ол жақсы адам.'),('Менің досм келді.','Менің досым келді.'),('Біз бірге жүмыс істейміз.','Біз бірге жұмыс істейміз.'),('Ол жаңа сәз айтты.','Ол жаңа сөз айтты.'),('Сенің уйің үлкен.','Сенің үйің үлкен.'),('Бүгінгі сабақ кызықты.','Бүгінгі сабақ қызықты.'),('Мен сурақ қойдым.','Мен сұрақ қойдым.'),('Ол агылшын тілін үйренеді.','Ол ағылшын тілін үйренеді.'),('Кітапахна ашық.','Кітапхана ашық.'),('Ол білімді окушы.','Ол білімді оқушы.'),('Қалада коп адам бар.','Қалада көп адам бар.'),('Мен суды иштім.','Мен суды іштім.'),('Аспан кок.','Аспан көк.'),('Біз ертнң барамыз.','Біз ертең барамыз.'),('Ол кіттап алды.','Ол кітап алды.'),('Мен кітап оқимын.','Мен кітап оқимын.'),('Бүгін күн жылы.','Бүгін күн жылы.'),('Біз бірге жұмыс істейміз.','Біз бірге жұмыс істейміз.'),('Ол жақсы адам.','Ол жақсы адам.'),('Мен сұрақ қойдым.','Мен сұрақ қойдым.'),('Мен қазақ тілін үйренемін.','Мен қазақ тілін үйренемін.'),('Ол жаңа сөз айтты.','Ол жаңа сөз айтты.'),('Әсем кітап оқиды.','Әсем кітап оқиды.'),('Трансформер мәтінді өңдейді.','Трансформер мәтінді өңдейді.'),('Сен мектепке барасың.','Сен мектепке барасың.')]
def evaluate():
 tp=fp=fn=correct=changed=clean=0;rows=[];start=time.perf_counter();word_re=r'[^\W\d_]+';coverage=set(dictionary('kk')[0]);method=''
 for text,expected in PAIRS:
  a=list(re.finditer(word_re,text));b=list(re.finditer(word_re,expected));gold={i for i,(x,y) in enumerate(zip(a,b)) if x.group()!=y.group()};d=spell(text);method=d['method'];pred={i:x for i,m in enumerate(a) for x in d['issues'] if x['start']==m.start()};p=set(pred);tp+=len(p&gold);fp+=len(p-gold);fn+=len(gold-p);clean+=len(a)-len(gold);actual=text
  fixes=[]
  for i,x in pred.items():
   if x['suggestions']:
    v=x['suggestions'][0];fixes.append((x['start'],x['end'],v));correct+=int(i in gold and v==b[i].group());changed+=int(i not in gold and v!=a[i].group())
  for s,e,v in reversed(fixes):actual=actual[:s]+v+actual[e:]
  rows.append({'text':text,'expected':expected,'actual':actual,'ok':actual==expected,'missing_gold_forms':[b[i].group() for i in gold if b[i].group().casefold() not in coverage],'reason':'First candidate / dictionary coverage; names and terms may be false positives' if actual!=expected else 'Matches reference'})
 div=lambda a,b:round(a/b,4) if b else 0
 return {'method':method,'context':'Not evaluated; model required. See lab14/README.md','metrics':{'precision':div(tp,tp+fp),'recall':div(tp,tp+fn),'correction_accuracy':div(correct,tp+fn),'unnecessary_changes':div(changed,clean),'ms_per_sentence':round((time.perf_counter()-start)*1000/len(PAIRS),2)},'rows':rows}
if __name__=='__main__':print(json.dumps(evaluate(),ensure_ascii=False,indent=2))

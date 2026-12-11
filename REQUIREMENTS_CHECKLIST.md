# Талаптарды тексеру
| Талап | Файл/күй |
|---|---|
| TextRank, ROUGE-L, сөз шегі, сандар | backend/core.py, rank/rouge/summarize; тексерілді |
| KazLLM, hybrid, sections, multi | core.summarize; интеграция бар, модель тексерілмеген; multi бос жол бойынша |
| Мәтінді оқу, сөз сақтау | frontend/static/app.js readerControls; шағын сөздік, сөз табы/контекст автоматты толық емес |
| Жаттығулар | backend/practice.py; реттеу, бос орын, сөз аударма, диктант, мәтіннің дәл сәйкестігі, негізгі ой эталоны; толық семантикалық түсіну сұрақтары жоқ |
| 300+ сөз, start/end, 3 ұсыныс | data/kk.txt, core.spell; резервтік алгоритм сыналды, SymSpellPy орнатылмаған |
| 30 сөйлем, метрикалар | lab14/evaluation.py, reports/; орындалды |
| GEC салыстыру | app.py context, lab14/README.md; нақты модель өлшенбеген |
| NMT train/dev/test, vocab, checkpoint, график | lab14/nmt.py, data/nmt; шағын оқыту орындалды, 31k корпус жоқ |
| BLEU | lab14/nmt.py evaluate; SacreBLEU қажет, тексерілмеді |
| 6 бағыт аударма | core.translate; NLLB салмақтары жоқ, тексерілмеді |
| Grok | core.grok, tutor; API кілті қажет, нақты жауап тексерілмеді |
| SQLite сөздік, қайталау, статистика | backend/store.py; тесттен өтті |
| Интерфейс 3 тіл, деңгейлер | frontend/static/app.js; негізгі мәтіндер, техникалық белгілер ішінара ағылшынша; браузер тесті шектеулі |
| Кешенді мәтін | pipelineControls; мәтін беттер арасында сақталады; қолмен ауысу |
| Кеңейтім | extension/; синтаксис тексерілді, браузерде орнатылмаған, сөздікке сақтау жоқ |
| Windows install/start | .bat; Windows-та орындалмаған |

# Тестілеу нәтижелері
- `python -m unittest discover -s tests -v`: 12 тест, нәтижесі `reports/unit.log`.
- `node --check frontend/static/app.js`, `node --check extension/background.js`: синтаксис тексерілді.
- Екі TextRank тәжірибесі және 30 емле сөйлемі орындалды; JSON есептері `reports/`.
- PyTorch шағын NMT, 2 эпоха: train/validation loss нақты есептелді, inference орындалды. Төмен сапа, толық модель емес; SacreBLEU орнатылмағандықтан BLEU есептелген жоқ.
- Flask, SymSpellPy орнату пакет көзі қолжетімсіз болғандықтан орындалмады. Python 3.13 ортадағы резервтік алгоритмдер тексерілді. Windows 3.11 тексерілмеді.
- Chromium Playwright тесті localhost-қа кіру шектеуінен (ERR_BLOCKED_BY_ADMINISTRATOR) басталмады. UI толық функционалдық тесттен өтті деп саналмайды.
- KazLLM, GEC, NLLB, Grok, TTS және браузер кеңейтімінің нақты жұмысын бұл ортада тексеру мүмкін болмады. Модель салмақтары мен API кілті берілмеген.

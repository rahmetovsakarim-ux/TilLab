# №14 есеп

Әдіс: Damerau-Levenshtein fallback

- precision: 0.5556
- recall: 1.0
- correction_accuracy: 0.75
- unnecessary_changes: 0.1974
- ms_per_sentence: 3.31

Қате шешімдер (бірінші ұсыныс; сөздік қамтуы шектеулі):

- Мен казак тілін үйренемін. → Мен қазақ білім үйренемін.; эталон: Мен қазақ тілін үйренемін.. First candidate / dictionary coverage; names and terms may be false positives; сөздікте жоқ эталон: []
- Сен мектепке барасын. → Сен мектепке барамын.; эталон: Сен мектепке барасың.. First candidate / dictionary coverage; names and terms may be false positives; сөздікте жоқ эталон: ['барасың']
- Менің досм келді. → Менің дос келді.; эталон: Менің досым келді.. First candidate / dictionary coverage; names and terms may be false positives; сөздікте жоқ эталон: ['досым']
- Біз бірге жүмыс істейміз. → Біз бірге жұмыс істеймін.; эталон: Біз бірге жұмыс істейміз.. First candidate / dictionary coverage; names and terms may be false positives; сөздікте жоқ эталон: []
- Ол жаңа сәз айтты. → Ол жаңа сіз айтты.; эталон: Ол жаңа сөз айтты.. First candidate / dictionary coverage; names and terms may be false positives; сөздікте жоқ эталон: []
- Сенің уйің үлкен. → Сенің уйің үлкен.; эталон: Сенің үйің үлкен.. First candidate / dictionary coverage; names and terms may be false positives; сөздікте жоқ эталон: ['үйің']
- Бүгінгі сабақ кызықты. → Бүгін сабақ қызықты.; эталон: Бүгінгі сабақ қызықты.. First candidate / dictionary coverage; names and terms may be false positives; сөздікте жоқ эталон: []
- Мен сурақ қойдым. → Мен сұрақ оқыдым.; эталон: Мен сұрақ қойдым.. First candidate / dictionary coverage; names and terms may be false positives; сөздікте жоқ эталон: []

Контекстік модель және BLEU тексерілмеген. Шағын NMT 2 эпоха оқытылды, сапасы төмен.

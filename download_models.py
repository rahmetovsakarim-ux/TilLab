import argparse
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('model',choices=['nllb']);a=p.parse_args()
from transformers import AutoTokenizer,AutoModelForSeq2SeqLM
name='facebook/nllb-200-distilled-600M';dest=Path(__file__).parent/'models'/'nllb';AutoTokenizer.from_pretrained(name).save_pretrained(dest);AutoModelForSeq2SeqLM.from_pretrained(name).save_pretrained(dest);print(dest)

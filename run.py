"""Offline reporting by default. Inference is opt-in."""
import csv
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LABELS = ('bearish', 'bullish', 'neutral')


def infer():
    from datasets import load_dataset
    from transformers import pipeline
    ds = load_dataset('zeroshot/twitter-financial-news-sentiment',
                      split='validation').shuffle(seed=42)
    model = 'TinyLlama/TinyLlama-1.1B-Chat-v1.0'
    generator = pipeline('text-generation', model=model, device=-1)
    counts = dict.fromkeys(LABELS, 0)
    for i, row in enumerate(ds):
        actual = LABELS[row['label']]
        if counts[actual] >= 10:
            continue
        prompt = 'Classify financial sentiment. Reply with exactly one word: bearish, bullish or neutral. Text: ' + row['text']
        chat = generator.tokenizer.apply_chat_template(
            [{'role': 'user', 'content': prompt}], tokenize=False, add_generation_prompt=True)
        raw = generator(chat, do_sample=False, max_new_tokens=8,
                        return_full_text=False, add_special_tokens=False)[0]['generated_text']
        label = raw.strip().lower().strip('.!')
        counts[actual] += 1
        yield model, i, actual, label if label in LABELS else 'invalid'
        if sum(counts.values()) == 30:
            return
    raise ValueError('Insufficient class coverage')


def evaluate(db, rows):
    db.execute('CREATE TABLE predictions(model TEXT, item INTEGER, actual TEXT, predicted TEXT, PRIMARY KEY(model,item))')
    db.executemany('INSERT INTO predictions VALUES(?,?,?,?)', rows)
    return db.execute((ROOT/'sql/evaluate.sql').read_text())


def report(cursor):
    print(*(c[0] for c in cursor.description), sep=' | ')
    for row in cursor:
        print(*row, sep=' | ')


if __name__ == '__main__':
    db = sqlite3.connect(':memory:')
    with (ROOT/'historical.csv').open() as f:
        db.execute('CREATE TABLE history(model TEXT PRIMARY KEY, accuracy REAL, macro_f1 REAL)')
        db.executemany('INSERT INTO history VALUES(?,?,?)', list(csv.reader(f))[1:])
    report(db.execute((ROOT/'sql/benchmark.sql').read_text()))
    if '--infer' in sys.argv:
        rows = list(infer())
        with open('predictions.csv', 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['model','item','actual','predicted'])
            writer.writerows(rows)
        report(evaluate(db, rows))
        report(db.execute('SELECT actual,predicted,count(*) AS items FROM predictions GROUP BY actual,predicted'))

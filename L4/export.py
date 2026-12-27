# uv run --with xlsxwriter export.py
import csv, xlsxwriter
from math import log10
from pathlib import Path
from itertools import groupby

folder = Path('input/Steam')
with (folder/'fields.csv').open(encoding='utf-8-sig') as f:
    fields = list(csv.DictReader(f))

def scale(x, field):
    a, b = float(field['train_min']), float(field['train_max'])
    if field['scale'] != 'linear':
        x, a, b = [log10(1+v) for v in (x,a,b)]
    return round((x-a)/(b-a), 8) if a != b else 0

def save(name, rows, cols):
    with xlsxwriter.Workbook(folder/f'{name}.xlsx', {'constant_memory': True}) as book:
        sheet = book.add_worksheet('Лист1')
        sheet.write_row(0, 0, [c['column'] for c in cols])
        for i, row in enumerate(rows, 1):
            sheet.write_row(i, 0, row)

def balanced(games):
    from bisect import bisect_left
    from random import Random

    rng = Random(42)
    groups = [[] for _ in range(6)]
    for game in games:
        i = bisect_left([10, 100, 1000, 10000, 100000], float(game['reviews']))
        groups[i].append(game)

    rows = []
    for group, count in zip(groups, [150, 200, 200, 200, 190, 60]):
        rows.extend(rng.sample(group, count))
    rng.shuffle(rows)
    return rows

with (folder/'games.csv').open(encoding='utf-8-sig', newline='') as f:
    for name, games in groupby(csv.DictReader(f), key=lambda g: g['set']):
        if name == 'train':
            games = list(games)
            sample = balanced(games)
            save('pilot2', [[scale(float(g[c['feature']]), c) for c in fields] for g in sample], fields)
        cols = fields[:-4] if name == 'demo' else fields
        rows = [[scale(float(g[c['feature']]), c) for c in cols] for g in games]
        save(name, rows, cols)
        if name == 'train': save('pilot', rows[:1000], cols)
        if name == 'valid': save('pilot_check', rows[:200], cols)

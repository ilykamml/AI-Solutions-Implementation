# uv run --with orjson prepare.py
import csv, random, re, orjson
from collections import Counter, defaultdict
from datetime import date, datetime
from math import sin, cos, pi, sqrt
from pathlib import Path

out = Path('input/Steam')
out.mkdir(parents=True, exist_ok=True)
db = orjson.loads(Path('D:/dloads/games.json').read_bytes())
snapshot = date(2026, 12, 27)
demo = '284160 1091500 3240220 2001120 108600 1167630'.split()
rng = random.Random(42)

def released(g):
    try:
        return datetime.strptime(g['release_date'], '%b %d, %Y').date()
    except ValueError:
        return date.max

def reviews(g):
    return g['positive'] + g['negative']

def eligible(g):
    return (2021 <= g['day'].year <= 2025 and g['days'] >= 365 and reviews(g)
            and g['tags'] and g['developers'] and g['estimated_owners'] != '0 - 0'
            and not re.search(r'\b(playtest|demo|dedicated server)\b', g['name'], re.I)
            and not set(g['genres']) & set('Utilities|Design & Illustration|Animation & Modeling|Game Development|Video Production|Education|Audio Production|Photo Editing|Software Training|Web Publishing|Accounting'.split('|')))

for g in db.values():
    g['day'] = released(g)
    stamp = g.get('last_updated')
    g['days'] = ((date.fromisoformat(stamp[:10]) if stamp else snapshot) - g['day']).days

ids = [i for i,g in db.items() if i not in demo and eligible(g)]
for genre in ['Puzzle','Racing']:
    demo.append(rng.choice([i for i in sorted(ids) if genre in db[i]['tags'] and 25 <= reviews(db[i]) <= 150]))
ids = sorted(set(ids) - set(demo))
rng.shuffle(ids)
n = len(ids)//10
groups = dict(train=ids[2*n:], valid=ids[n:2*n], test=ids[:n], demo=demo)
train = set(groups['train'])

# Предыдущие релизы считаем по дате. В рейтингах не используем ответы проверочных игр.
dev, pub = defaultdict(list), defaultdict(list)
for i,g in sorted(db.items(), key=lambda pair: pair[1]['day']):
    d = next(iter(g['developers']), None)
    p = next(iter(g['publishers']), None)
    older = [j for j in dev[d] if db[j]['day'] < g['day']]
    known = [db[j] for j in older if j in train and reviews(db[j])]
    r = sum(map(reviews, known))
    g['history'] = [len(older), sum(day < g['day'] for day in pub[p]), int(bool(d and d==p)), len(g['developers']),
                    int(not older), (g['day']-db[older[0]]['day']).days if older else 0,
                    sum(x['positive'] for x in known)/r if r else 0, r/len(known) if known else 0, int(bool(r))]
    if d: dev[d].append(i)
    if p: pub[p].append(g['day'])

cats = 'Single-player|Multi-player|Online Co-op|Shared/Split Screen Co-op|Steam Workshop|Steam Trading Cards|In-App Purchases|Includes level editor'.split('|')
genres = 'Indie Casual Action Adventure Simulation Strategy RPG Sports Racing'.split()
def tags(g):
    return set(g['tags']) - set(cats+genres+['Early Access','Free to Play','VR'])
freq = Counter(t for i in groups['train'] for t in sorted(tags(db[i])))
names = 'price_usd free month_sin month_cos days age_rating languages audio achievements dlc early_access ai screenshots videos description_chars website controller vr linux mac price_approx date_proxy coop_max_est coop_known'.split()
names += cats + 'dev_games pub_games self_published studios debut dev_days prior_rating prior_reviews prior_known'.split()
names += ['genre:'+s for s in genres]
chosen = [t for t,count in freq.most_common(128-len(names))]
names += ['tag:'+s for s in chosen]

def price_info(g):
    if g.get('initial_price'):
        return g['initial_price'], 'base'
    price, off = g['price'], int(g['discount'] or 0)
    if not price:
        return 0, 'free' if 'Free To Play' in g['genres'] or 'Free to Play' in g['tags'] else 'unknown'
    if not off:
        return price, 'listed'
    # Цена в центах с окончанием .99 или .49, совместимая со скидкой.
    cents = round(price*100)
    for base in range(cents*100//max(1,100-off), min(20000,(cents*100+99)//max(1,100-off)+1)):
        if base%100 in (49,99) and base*(100-off)//100 == cents:
            return base/100, '*'
    return price, 'listed_discount'

def features(g):
    c, ge = set(g['categories']), set(g['genres'])
    free = 'Free To Play' in ge or 'Free to Play' in g['tags']
    price, status = price_info(g)
    g['price_status'] = status
    month = 2*pi*g['day'].month/12
    text = g['about_the_game']
    m = re.search(r'\b(?:up to |1\s*[-–]\s*|2\s*[-–]\s*)([2-9]|1\d|20|24|32|64) players?\b', text, re.I)
    cap = int(m[1]) if m and 'Co-op' in c and 'PvP' not in c else 0
    x = [round(price,2),free,sin(month),cos(month),g['days'],g['required_age'],
         len(g['supported_languages']),len(g['full_audio_languages']),g['achievements'],g['dlc_count'],
         'Early Access' in ge,g.get('uses_ai',False),len(g['screenshots']),len(g['movies']),len(text),
         bool(g['website']),any('controller support' in s.lower() for s in c),
         'VR' in g['tags'] or any(s.startswith('VR ') for s in c),g['linux'],g['mac'],
         status in ('*','listed_discount','unknown'),not g.get('last_updated'),cap,cap>0]
    x += [s in c for s in cats] + g['history'] + [s in ge for s in genres] + [s in g['tags'] for s in chosen]
    lo,hi = map(int,g['estimated_owners'].split(' - '))
    y = [reviews(g),g['positive']/reviews(g),g['peak_ccu'],sqrt(lo*hi) if lo else hi/2]
    return list(map(float,x+y))

rows = {i:features(db[i]) for i in ids+demo}
names += ['reviews','positive_share','daily_ccu','owners_proxy']
logs = set('price_usd achievements dlc description_chars dev_games pub_games prior_reviews reviews daily_ccu owners_proxy'.split())
def save(file,header,data):
    with (out/file).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(header)
        w.writerows(data)

bounds = [(min(col),max(col)) for col in zip(*(rows[i] for i in groups['train']))]
cols = [f'x{i+1}' for i in range(128)] + ['d1','d2','d3','d4']
assert len(names)==len(cols)
save('fields.csv',['column','feature','scale','train_min','train_max'],
     ([k,s,'log10(1+x)' if s in logs else 'linear',a,b] for k,s,(a,b) in zip(cols,names,bounds)))
save('games.csv',['set','id','name','release','updated','owners_range','price_status']+names,
     ([key,i,db[i]['name'],db[i]['day'],db[i].get('last_updated'),db[i]['estimated_owners'],db[i]['price_status']]+rows[i] for key,items in groups.items() for i in items))
for k,v in groups.items(): print(k,len(v))
for i in demo: print(i,db[i]['name'],rows[i][-4:])
print('constant', [s for s,(a,b) in zip(names,bounds) if a==b])
print('tags',len(freq),len(chosen),'coop',sum(rows[i][23] for i in ids))

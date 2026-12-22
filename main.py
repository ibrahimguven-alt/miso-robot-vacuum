"""Miso • Python 3.8+ | Q-learning ve yerel haritalama."""
import json
import random
import webbrowser
from collections import defaultdict, deque
from pathlib import Path

ALPHA, GAMMA, EPSILON = 0.6, 0.9, 0.2
EPISODES = 16
DIRECTIONS = [(0,-1), (1,0), (0,1), (-1,0)]
W, H = 24, 16
HOME = (0, 8)
# Tür, sütun, satır, genişlik, yükseklik
ITEMS = [
    ['sofa',2,1,6,2], ['coffee',3,5,4,1], ['tv',11,2,1,4],
    ['plant',0,0,1,1], ['plant',10,7,1,1], ['chair',1,6,1,2],
    ['bed',16,0,5,5], ['night',14,0,1,1], ['night',22,0,1,1],
    ['closet',23,2,1,4], ['plant',14,6,1,1],
    ['kitchen',0,10,2,6], ['sink',2,15,4,1], ['table',5,11,4,3],
    ['plant',11,15,1,1], ['desk',16,14,5,2], ['seat',18,13,1,1],
    ['book',23,10,1,5], ['plant',14,15,1,1], ['plant',23,9,1,1]
]
WALLS = {(12,y) for y in range(H) if y not in (6,7,10,11)}
WALLS |= {(x,8) for x in range(W) if x not in (0,1,2,8,9,17,18)}
BLOCKED = WALLS | {(i,j) for _,x,y,w,h in ITEMS
                   for i in range(x,x+w) for j in range(y,y+h)}
FLOOR = {(x,y) for x in range(W) for y in range(H)} - BLOCKED


def neighbors(p):
    return [(p[0]+dx, p[1]+dy) for dx,dy in DIRECTIONS]


def route(start, targets, known):
    """Yalnızca sensörün gördüğü zeminde en yakın hedefe ilk adım."""
    queue = deque([(start, None)])
    seen = {start}
    while queue:
        p, first = queue.popleft()
        if p in targets:
            return first
        for a, n in enumerate(neighbors(p)):
            if n in known and n not in seen:
                seen.add(n)
                queue.append((n, a if first is None else first))
    raise ValueError("Bilinen haritada hedefe ulaşılamıyor.")


def train(count=EPISODES, seed=42):
    rng = random.Random(seed)
    q = defaultdict(lambda: [0.0]*4)
    known = {HOME}
    runs = []
    for episode in range(count):
        pos, heading = HOME, 1
        clean, frames = {HOME}, []
        epsilon = max(.01, EPSILON * .80**episode)
        repeats = 0

        def observe():
            # Simülatörün gerçek haritasına yalnızca yakınlık sensörü bakar.
            near = neighbors(pos)
            known.update(n for n in near if n in FLOOR)
            # 0 engel, 1 temiz, 2 kirli
            return tuple(0 if n not in known else 1 if n in clean else 2
                         for n in near) + (heading,)

        state = observe()
        while True:
            dirty = known - clean
            row = q[state]
            values = [round(v, 2) for v in row]
            if not dirty:
                if pos == HOME:
                    break
                action, mode = route(pos, {HOME}, known), 'dock'
            elif 2 not in state[:4] or repeats >= 4:
                action, mode = route(pos, dirty, known), 'path'
            elif rng.random() < epsilon:
                action, mode = rng.randrange(4), 'explore'
            else:
                best = [i for i,v in enumerate(row) if v == max(row)]
                action, mode = rng.choice(best), 'learn'

            target = neighbors(pos)[action]
            if target not in known:
                reward = -5
            else:
                reward = 10 if target not in clean else -1
                if mode == 'dock' and target == HOME:
                    reward = 15
                pos, heading = target, action
                clean.add(pos)
            repeats = 0 if reward > 0 else repeats+1
            future = observe()
            terminal = known == clean and pos == HOME
            # Dönüş kontrolü ayrı, temizlik hedefi tamamlandığında gelecek değer sıfır.
            if mode != 'dock':
                next_value = 0 if known == clean else max(q[future])
                row[action] += ALPHA * (reward + GAMMA*next_value - row[action])
            frames.append([*pos, action, reward, mode, values, len(known), len(clean),
                           round(row[action],2)])
            state = future
            if terminal:
                break
        assert clean == FLOOR and pos == HOME, FLOOR-clean
        runs.append(dict(eps=round(epsilon*100,1), frames=frames))
    return dict(w=W,h=H,home=HOME,walls=sorted(WALLS),items=ITEMS,
                total=len(FLOOR),runs=runs,alpha=ALPHA,gamma=GAMMA)


if __name__ == '__main__':
    root = Path(__file__).resolve().parent
    html = (root/'oyun.html').read_text(encoding='utf-8')
    output = root/'Miso.html'
    output.write_text(html.replace('__DATA__', json.dumps(train(),separators=(',',':'))),
                      encoding='utf-8')
    print('Simülasyon hazır:', output)
    webbrowser.open(output.as_uri())

"""Candidate respellings of Italian loanwords (16 Dec 2026): makes vecandaudio/<clip id>-A.mp3 and -B.mp3 with Diego, from cand.json.
Only for Andrew to listen to and choose; nothing in the apps uses these clips."""
import asyncio, json, os, sys
import edge_tts
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'vecandaudio')
VOICE = 'it-IT-DiegoNeural'

async def one(name, text, sem, st):
    dest = os.path.join(OUT, name + '.mp3')
    if os.path.exists(dest):
        return
    async with sem:
        last = None
        for attempt in range(4):
            try:
                tmp = dest + '.part'
                await edge_tts.Communicate(text, VOICE).save(tmp)
                if os.path.getsize(tmp) < 800:
                    raise RuntimeError('too small')
                os.replace(tmp, dest); st['done'] += 1; return
            except Exception as e:
                last = e; await asyncio.sleep(2 + attempt * 3)
        st['failed'].append((name, str(last)[:100]))

async def main():
    os.makedirs(OUT, exist_ok=True)
    rows = json.load(open(os.path.join(HERE, 'cand.json'), encoding='utf-8'))
    st = {'done': 0, 'failed': []}; sem = asyncio.Semaphore(4)
    await asyncio.gather(*[one(r['id'] + '-' + v, r[v], sem, st) for r in rows for v in ('A', 'B')])
    print('made', st['done'], 'failed', len(st['failed']), st['failed'][:5])
    if st['failed']:
        sys.exit(1)
asyncio.run(main())

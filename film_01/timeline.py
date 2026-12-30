"""Writes timeline.json (shots, dialogue, impacts in film seconds) and Hindi subtitles from the scene files.  python timeline.py <out dir>"""
import sys, os, json, importlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy; import film  # noqa
ASK = ('मिल गई', 'डर लगा', 'इसमें पापा हैं', 'पुरानी मशीन की है', 'डिब्बा ना', 'और पापा की रील', 'कल से यहाँ पार्किंग होगी आपा', 'बाल भी बैठा दूँ क्या', 'अगर रील में भी पापा नहीं हुए तो', 'अब राज़ कैसे रखेगा छोटे')
SHOUT = ('हाँ', 'नीचे देख', 'बंटी', 'मेरी तरफ़ धकेल', 'खाली है', 'बोर्ड वाले की', 'शो तो मुफ़्त है', 'बढ़िया अब छोड़ दे', 'पट्टे की असल प्रति', 'नहीं')
def punct(t): return t + ('?' if t in ASK or any(w in t.split() for w in ('कैसे', 'कहाँ', 'किसकी', 'कौन', 'किसे', 'कितनी')) else '!' if t in SHOUT else '।')
def main(out):
    T, t0 = [], 0.
    for i in range(1, 13):
        q = importlib.import_module('scenes.seq%02d' % i)
        for s in q.SHOTS: T.append(dict(seq=i, name=s.name, start=round(t0, 3), secs=s.n / film.FPS, place=s.place, look=s.look, hits=[round(t0 + h, 3) for h in s.hits], lines=[(w, punct(x), round(t0 + a, 3), round(t0 + b, 3)) for w, x, a, b in s.lines])); t0 += s.n / film.FPS
    os.makedirs(out, exist_ok=True); json.dump(T, open(os.path.join(out, 'timeline.json'), 'w'), ensure_ascii=False, indent=0)
    tc = lambda x: '%02d:%02d:%02d,%03d' % (x // 3600, x // 60 % 60, x % 60, round(x % 1 * 1000) % 1000); n = 0; seen = set()
    with open(os.path.join(out, 'subtitles_hi.srt'), 'w') as f:
        for s in T:
            for w, x, a, b in s['lines']:
                if (x, round(a)) in seen: continue
                seen.add((x, round(a))); n += 1; f.write(f'{n}\n{tc(a)} --> {tc(b + .35)}\n{x}\n\n')
    print('film', t0, 's,', len(T), 'shots,', n, 'lines')
if __name__ == '__main__': main(sys.argv[1])

"""Lay a recorded narration (TTS) onto a biology video and re-time every scene to the voice.

    python tools/voice_sync.py <lesson-id> <audio> [<audio> ...]

* one file per lesson (paragraphs separated by pauses) or one file per paragraph, in order.
* needs out/<id>/info.json from a previous render (the narration script the audio was made from).
Writes content/<id>.voice.json (per-scene speed factors), re-renders, and muxes voice + ducked music + sfx
into videos/<id>.mp4."""
import glob, json, os, subprocess, sys, wave
import numpy as np

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 44100
lid, files = sys.argv[1], sys.argv[2:]
out = f'{root}/out/{lid}'


def load(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def frames_db(x, hop=0.02):
    k = int(hop * SR); n = len(x) // k
    r = np.sqrt(np.mean(x[: n * k].reshape(n, k) ** 2, axis=1) + 1e-12)
    return 20 * np.log10(r / (np.max(r) + 1e-9) + 1e-9), hop


def trim(x, thr=-40):
    db, hop = frames_db(x)
    on = np.where(db > thr)[0]
    if not len(on):
        return x
    a, b = max(0, on[0] - 2), min(len(db), on[-1] + 3)
    return x[int(a * hop * SR): int(b * hop * SR)]


def pauses(x, thr=-40, min_len=0.32):
    db, hop = frames_db(x)
    quiet = db < thr; res = []; i = 0
    while i < len(quiet):
        if quiet[i]:
            j = i
            while j < len(quiet) and quiet[j]:
                j += 1
            if (j - i) * hop >= min_len:
                res.append(((i + j) / 2 * hop, (j - i) * hop))
            i = j
        else:
            i += 1
    return res


def split(x, expected):
    """Pick len(expected)-1 pauses so paragraph lengths follow the script (longer pauses preferred)."""
    n = len(expected); T = len(x) / SR
    cand = pauses(x)
    if len(cand) < n - 1:
        cand = pauses(x, -34, 0.2)
    if len(cand) < n - 1:
        raise SystemExit(f'only {len(cand)} pauses found for {n} paragraphs: generate one file per paragraph instead')
    cum = np.cumsum(expected) / np.sum(expected) * T
    pos = np.array([c[0] for c in cand]); ln = np.array([c[1] for c in cand])
    S = len(cand); INF = 1e18
    cost = np.full((n, S), INF); back = np.zeros((n, S), dtype=int)
    for s in range(S):
        cost[1][s] = ((pos[s] - cum[0]) / T) ** 2 - 0.002 * ln[s]
    for k in range(2, n):
        best, arg = INF, -1
        for s in range(S):
            if s > 0 and cost[k - 1][s - 1] < best:
                best, arg = cost[k - 1][s - 1], s - 1
            if arg >= 0:
                cost[k][s] = best + ((pos[s] - cum[k - 1]) / T) ** 2 - 0.002 * ln[s]
                back[k][s] = arg
    s = int(np.argmin(cost[n - 1])); cuts = []
    for k in range(n - 1, 0, -1):
        cuts.append(pos[s]); s = back[k][s]
    cuts = [0.0] + sorted(cuts) + [T]
    return [trim(x[int(a * SR): int(b * SR)]) for a, b in zip(cuts, cuts[1:])]


info = json.load(open(f'{out}/info.json'))
wps = info.get('voWps', 1.95)
paras = [(i, p) for i, p in enumerate(info['vo'] or []) if p]
exp = [p[-1]['t'] + p[-1]['d'] - p[0]['t'] for i, p in paras]
words = [sum(len(q['s'].split()) for q in p) / wps for i, p in paras]
if len(files) == len(paras):
    segs = [trim(load(f)) for f in files]
else:
    x = np.concatenate([load(f) for f in sorted(files)])
    segs = split(x, exp)
scale = {}
for (i, p), e, w, sgm in zip(paras, exp, words, segs):
    a = len(sgm) / SR
    gaps = max(0.0, e - w)
    scale[i] = round(w / max(0.35 * w, a - gaps * 0.8), 4)
    print(f'scene {i:3d}: script {e:6.1f}s  voice {a:6.1f}s  speed x{scale[i]:.2f}')
json.dump({'scale': scale}, open(f'{root}/content/{lid}.voice.json', 'w'))
# re-render with the new timing
for f in glob.glob(f'{out}/chunk_*.mp4') + [f'{out}/info.json']:
    os.remove(f)
subprocess.run(['node', f'{root}/tools/render.cjs', lid, '--out', out, '--crf', '25'], check=True)
info = json.load(open(f'{out}/info.json'))
new = [p for p in info['vo'] if p]
voice = np.zeros(int((info['total'] + 1) * SR), dtype=np.float32)
for p, sgm in zip(new, segs):
    k = int(p[0]['t'] * SR); m = min(len(sgm), len(voice) - k)
    voice[k: k + m] += sgm[:m]
pcm = (np.clip(voice, -1, 1) * 32767).astype('<i2')
with wave.open(f'{out}/voice.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
subprocess.run([sys.executable, f'{root}/audio/synth.py', f'{out}/info.json', f'{out}/audio.wav', lid, f'{out}/voice.wav'], check=True)
dst = f'{root}/videos/{lid}.mp4'
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{out}/video_silent.mp4', '-i', f'{out}/audio.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', dst], check=True)
print(dst, f'{info["total"] / 60:.1f} min')

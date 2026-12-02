"""python tools/vo_export.py <lesson-id> [...]  ->  narration/<id>.txt (TTS-ready), narration/<id>_timed.txt, narration/<id>.srt
Reads out/<id>/info.json written by the renderer (needs a lesson with `vo: true`)."""
import json, os, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def ts(t, srt=False):
    t = max(0.0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f'{h:02d}:{m:02d}:{int(s):02d},{int(round((s % 1) * 1000)) % 1000:03d}' if srt else (f'{h}:{m:02d}:{s:04.1f}' if h else f'{m}:{s:04.1f}')


def export(lid, title=None):
    info = json.load(open(f'{root}/out/{lid}/info.json'))
    vo = info.get('vo') or []
    os.makedirs(f'{root}/narration', exist_ok=True)
    paras, timed, srt, k = [], [], [], 0
    for i, parts in enumerate(vo):
        if not parts:
            continue
        sc = info['scenes'][i]
        for p in parts:
            if not p['s'].rstrip().endswith(('.', '،', '؟', '!', ':', '؛', '?')):
                p['s'] = p['s'].rstrip() + '.'
        paras.append(' '.join(p['s'] for p in parts))
        timed.append(f'[{len(paras):03d}] {ts(parts[0]["t"])} → {ts(parts[-1]["t"] + parts[-1]["d"])}   (المشهد {i + 1}: {sc.get("title") or sc["type"]})\n' + '\n'.join(f'      {ts(p["t"])}  {p["s"]}' for p in parts))
        for p in parts:
            k += 1; srt.append(f'{k}\n{ts(p["t"], True)} --> {ts(p["t"] + p["d"] - 0.15, True)}\n{p["s"]}\n')
    hdr = f'{title or lid} · مدة الفيديو {ts(info["total"])} · سرعة القراءة المقدّرة {info.get("voWps", 1.95)} كلمة/ثانية'
    open(f'{root}/narration/{lid}.txt', 'w', encoding='utf-8').write('\n\n'.join(paras) + '\n')
    open(f'{root}/narration/{lid}_timed.txt', 'w', encoding='utf-8').write(hdr + '\n' + '=' * 60 + '\n\n' + '\n\n'.join(timed) + '\n')
    open(f'{root}/narration/{lid}.srt', 'w', encoding='utf-8').write('\n'.join(srt))
    words = sum(len(p.split()) for p in paras)
    print(f'{lid}: {len(paras)} paragraphs, {words} words, video {ts(info["total"])}')


if __name__ == '__main__':
    for a in sys.argv[1:]:
        export(a)

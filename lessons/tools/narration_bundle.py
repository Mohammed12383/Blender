"""Bundle every biology narration script into narration/ALL_bio_narration.txt (with headings) + a zip for sharing."""
import json, os, sys, zipfile
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, f'{root}/tools')
from bio_readme import V
N = f'{root}/narration'
parts, words, secs = [], 0, 0
for lid, name in V:
    txt = open(f'{N}/{lid}.txt', encoding='utf-8').read().strip()
    info = json.load(open(f'{root}/out/{lid}/info.json'))
    w = len(txt.split()); words += w; secs += info['total']
    parts.append(f'══════ {lid} · {name} · مدة الفيديو {int(info["total"] // 60)}:{int(info["total"] % 60):02d} · {w} كلمة ══════\n\n{txt}\n')
open(f'{N}/ALL_bio_narration.txt', 'w', encoding='utf-8').write('\n\n'.join(parts))
z = sys.argv[1] if len(sys.argv) > 1 else f'{N}/bio_narration.zip'
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as f:
    f.write(f'{N}/README.md', 'README.md')
    f.write(f'{N}/ALL_bio_narration.txt', 'ALL_bio_narration.txt')
    for lid, _ in V:
        for suf in ('.txt', '_timed.txt', '.srt'):
            f.write(f'{N}/{lid}{suf}', f'{lid}{suf}')
print(len(V), 'scripts,', words, 'words,', round(secs / 60, 1), 'min of video ->', z)

"""Bundle narration scripts into narration/ALL_<subject>_narration.txt (with headings) + a zip for sharing.
python tools/narration_bundle.py [bio|phy|chem] [zip_path]"""
import json, os, sys, zipfile
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, f'{root}/tools')
subj = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in ('bio', 'phy', 'chem') else 'bio'
args = [a for a in sys.argv[1:] if a not in ('bio', 'phy', 'chem')]
V = __import__(subj + '_readme').V
N = f'{root}/narration'
parts, words, secs = [], 0, 0
for lid, name in V:
    txt = open(f'{N}/{lid}.txt', encoding='utf-8').read().strip()
    info = json.load(open(f'{root}/out/{lid}/info.json'))
    w = len(txt.split()); words += w; secs += info['total']
    parts.append(f'══════ {lid} · {name} · مدة الفيديو {int(info["total"] // 60)}:{int(info["total"] % 60):02d} · {w} كلمة ══════\n\n{txt}\n')
open(f'{N}/ALL_{subj}_narration.txt', 'w', encoding='utf-8').write('\n\n'.join(parts))
z = args[0] if args else f'{N}/{subj}_narration.zip'
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as f:
    f.write(f'{N}/README.md', 'README.md')
    f.write(f'{N}/ALL_{subj}_narration.txt', f'ALL_{subj}_narration.txt')
    for lid, _ in V:
        for suf in ('.txt', '_timed.txt', '.srt'):
            f.write(f'{N}/{lid}{suf}', f'{lid}{suf}')
print(len(V), 'scripts,', words, 'words,', round(secs / 60, 1), 'min of video ->', z)

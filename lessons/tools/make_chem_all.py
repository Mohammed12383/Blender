"""python tools/make_chem_all.py [--index-only] [--full] -> videos/all_chem.mp4: a time-index card (all chapter times on frame 0)
+ all 24 chemistry videos, with chapters. Kept under GitHub's 100 MB file limit by a two-pass re-encode whose video bitrate is
computed from the total length (ALL_MB target, default 97; ALL_W x ALL_H, default 854x480; --full keeps the 1280x720 stream copy)."""
import json, os, subprocess, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = f'{root}/videos'
INTRO = 25.0
U = lambda n, l: f'الوحدة {n} · الدرس {l}'
LESSONS = [
    ('chem_intro', 0, 'مقدمة', 'كيف تستخدم الدليل'),
    ('chem_u1l1', 1, U(1, '1-1'), 'الترابط الفلزي'), ('chem_u1l2', 1, U(1, '1-2'), 'العناصر الانتقالية'), ('chem_u1l3', 1, U(1, '1-3'), 'الفلزات القلوية'),
    ('chem_u1l4', 1, U(1, '1-4'), 'سلسلة النشاط'), ('chem_u1rev', 1, 'الوحدة 1 · مراجعة', 'الملخص وحلول الأسئلة'),
    ('chem_u2l1', 2, U(2, '2-1'), 'استخلاص الفلزات'), ('chem_u2l2', 2, U(2, '2-2'), 'الحديد والفولاذ'), ('chem_u2l3', 2, U(2, '2-3'), 'السبائك'),
    ('chem_u2l4', 2, U(2, '2-4'), 'التآكل والحماية'), ('chem_u2rev', 2, 'الوحدة 2 · مراجعة', 'الملخص وحلول الأسئلة'),
    ('chem_u3l1', 3, U(3, '3-1'), 'الكتل النسبية'), ('chem_u3l2', 3, U(3, '3-2'), 'المول'), ('chem_u3l3', 3, U(3, '3-3'), 'الكتل المتفاعلة'),
    ('chem_u3l4', 3, U(3, '3-4'), 'حجوم الغازات'), ('chem_u3l5', 3, U(3, '3-5'), 'المحاليل المتفاعلة'), ('chem_u3rev', 3, 'الوحدة 3 · مراجعة', 'الملخص وحلول الأسئلة'),
    ('chem_u4l1', 4, U(4, '4-1'), 'الألكانات'), ('chem_u4l2', 4, U(4, '4-2'), 'الألكينات'), ('chem_u4l3', 4, U(4, '4-3'), 'البترول والوقود'),
    ('chem_u4rev', 4, 'الوحدة 4 · مراجعة', 'الملخص وحلول الأسئلة'),
    ('chem_laws', 0, 'مراجعة نهائية', 'القوانين والمعادلات'), ('chem_exam', 0, 'مراجعة نهائية', 'أسئلة اختبار متوقعة'), ('chem_terms', 0, 'مراجعة نهائية', 'المصطلحات العلمية'),
]
def dur(path):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=duration', '-of', 'csv=p=0', path]).decode().strip())
def hms(s):
    s = int(round(s)); return f'{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}'
def ms(s):
    s = int(round(s)); return f'{s // 60}:{s % 60:02d}'
durs = [dur(f'{V}/{l[0]}.mp4') for l in LESSONS]
t = INTRO; items = []; starts = []
for (lid, unit, tag, name), d in zip(LESSONS, durs):
    starts.append(t); items.append(dict(time=hms(t), len=ms(d), unit=unit, tag=tag, name=name)); t += d
total = t
js = 'window.LESSON = ' + json.dumps(dict(id='chem_index', theme='chemreview', music='chemreview', label='الفهرس الزمني · الكيمياء',
     scenes=[dict(t='toc', len=INTRO, cols=3, top=142, title='شرح كيمياء العاشر – الكتاب كاملًا', sub='الفهرس الزمني · الفصل الأول · المدة الكلية ' + hms(total), terra='daw_wave_grin', items=items)]), ensure_ascii=False) + ';\n'
open(f'{root}/content/chem_index.js', 'w').write(js)
if '--index-only' in sys.argv:
    print('total', hms(total)); sys.exit()
subprocess.run([sys.executable, f'{root}/tools/produce.py', 'chem_index', '--crf', '25'], check=True)
idur = dur(f'{V}/chem_index.mp4'); print('intro', idur, 'expected', INTRO)
lst = [f'{V}/chem_index.mp4'] + [f'{V}/{l[0]}.mp4' for l in LESSONS]
cl = f'{root}/out/chem_concat.txt'; mt = f'{root}/out/chem_meta.txt'
open(cl, 'w').write(''.join(f"file '{p}'\n" for p in lst))
meta = ';FFMETADATA1\ntitle=شرح كيمياء العاشر – الكتاب كاملًا\n'
chap = [('الفهرس الزمني', 0, idur)] + [(f'{l[2]}: {l[3]}', s, s + d) for l, s, d in zip(LESSONS, [idur + (s - INTRO) for s in starts], durs)]
for title, a, b in chap:
    meta += f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={int(a * 1000)}\nEND={int(b * 1000)}\ntitle={title}\n'
open(mt, 'w').write(meta)
out = f'{V}/all_chem.mp4'
src = ['-f', 'concat', '-safe', '0', '-i', cl, '-i', mt, '-map', '0', '-map_metadata', '1', '-map_chapters', '1']
if '--full' in sys.argv:  # 1280x720 stream copy
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *src, '-c', 'copy', '-movflags', '+faststart', out], check=True)
else:  # two-pass at a bitrate that lands the file at ~ALL_MB, with 24 kbps mono audio
    ab = 24; mb = float(os.environ.get('ALL_MB', '97'))
    vb = int(os.environ.get('ALL_VBR', 0)) or int(mb * 8e3 / total - ab - 6)  # ~6 kbps container/rate-control overhead
    w, hh = os.environ.get('ALL_W', '854'), os.environ.get('ALL_H', '480'); log = f'{root}/out/chem_2pass'
    print('video', vb, 'kbps at', w, 'x', hh, 'for', hms(total))
    venc = ['-vf', f'scale={w}:{hh}:flags=lanczos', '-c:v', 'libx264', '-preset', 'slow', '-tune', 'animation', '-b:v', f'{vb}k', '-pix_fmt', 'yuv420p', '-passlogfile', log]
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', cl, *venc, '-pass', '1', '-an', '-f', 'mp4', '/dev/null'], check=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *src, *venc, '-pass', '2', '-c:a', 'aac', '-b:a', f'{ab}k', '-ac', '1', '-ar', '22050', '-movflags', '+faststart', out], check=True)
print(out, hms(dur(out)), round(os.path.getsize(out) / 1e6, 1), 'MB')
for it in items: print(it['time'], it['tag'], it['name'])

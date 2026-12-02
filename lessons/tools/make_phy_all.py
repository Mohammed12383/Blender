"""python tools/make_phy_all.py [--index-only] -> videos/all_phy.mp4: a time-index card (all chapter times on frame 0) + all 12 physics videos, with chapters.
Kept under GitHub's 100 MB file limit by a two-pass 960x540 re-encode (--full keeps the 1280x720 stream copy)."""
import json, os, subprocess, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = f'{root}/videos'
INTRO = 25.0
LESSONS = [
    ('phy_u1', 1, 'الوحدة 1 · الدروس 1-1 إلى 1-4', 'الشحنة الكهربائية'), ('phy_u2', 2, 'الوحدة 2 · الدرسان 2-1 و2-2', 'مخططات الدوائر الكهربائية'),
    ('phy_u3', 3, 'الوحدة 3 · الدرسان 3-1 و3-2', 'مخاطر الكهرباء'), ('phy_u4', 4, 'الوحدة 4 · الدروس 4-1 إلى 4-5', 'تأثيرات القوى'),
    ('phy_u5', 5, 'الوحدة 5 · الدروس 5-1 إلى 5-3', 'عزم القوة ومركز الكتلة'), ('phy_u6', 6, 'الوحدة 6 · الدروس 6-1 إلى 6-3', 'الشغل والقدرة'),
    ('phy_u7', 7, 'الوحدة 7 · الدرسان 7-1 و7-2', 'الضغط'), ('phy_u8', 8, 'الوحدة 8 · الدرس 8-1', 'فيزياء النواة'),
    ('phy_u9', 9, 'الوحدة 9 · الدروس 9-1 إلى 9-3', 'النشاط الإشعاعي'), ('phy_u10', 10, 'الوحدة 10 · الدروس 10-1 إلى 10-3', 'الاضمحلال وعمر النصف'),
    ('phy_u11', 11, 'الوحدة 11 · الدرس 11-1', 'احتياطات السلامة'), ('phy_review', 0, 'مراجعة سريعة', 'كل القوانين والوحدات'),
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
js = 'window.LESSON = ' + json.dumps(dict(id='phy_index', theme='phyreview', music='phyreview', label='الفهرس الزمني · الفيزياء',
     scenes=[dict(t='toc', len=INTRO, cols=2, top=142, title='شرح فيزياء العاشر – الكتاب كاملًا', sub='الفهرس الزمني · الفصل الأول · المدة الكلية ' + hms(total), terra='zar_wave_grin', items=items)]), ensure_ascii=False) + ';\n'
open(f'{root}/content/phy_index.js', 'w').write(js)
if '--index-only' in sys.argv:
    sys.exit()
subprocess.run([sys.executable, f'{root}/tools/produce.py', 'phy_index', '--crf', '25'], check=True)
idur = dur(f'{V}/phy_index.mp4'); print('intro', idur, 'expected', INTRO)
lst = [f'{V}/phy_index.mp4'] + [f'{V}/{l[0]}.mp4' for l in LESSONS]
cl = f'{root}/out/phy_concat.txt'; mt = f'{root}/out/phy_meta.txt'
open(cl, 'w').write(''.join(f"file '{p}'\n" for p in lst))
meta = ';FFMETADATA1\ntitle=شرح فيزياء العاشر – الكتاب كاملًا\n'
chap = [('الفهرس الزمني', 0, idur)] + [(f'{l[2]}: {l[3]}', s, s + d) for l, s, d in zip(LESSONS, [idur + (s - INTRO) for s in starts], durs)]
for title, a, b in chap:
    meta += f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={int(a * 1000)}\nEND={int(b * 1000)}\ntitle={title}\n'
open(mt, 'w').write(meta)
out = f'{V}/all_phy.mp4'
src = ['-f', 'concat', '-safe', '0', '-i', cl, '-i', mt, '-map', '0', '-map_metadata', '1', '-map_chapters', '1']
if '--full' in sys.argv:  # 1280x720 stream copy (~390 MB)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *src, '-c', 'copy', '-movflags', '+faststart', out], check=True)
else:  # two-pass 960x540 at ~52 kbps video + 28 kbps mono audio -> ~93 MB, under GitHub's 100 MB limit
    vb = os.environ.get('ALL_VBR', '52k'); log = f'{root}/out/phy_2pass'
    venc = ['-vf', 'scale=960:540:flags=lanczos', '-c:v', 'libx264', '-preset', 'medium', '-tune', 'animation', '-b:v', vb, '-pix_fmt', 'yuv420p', '-passlogfile', log]
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', cl, *venc, '-pass', '1', '-an', '-f', 'mp4', '/dev/null'], check=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *src, *venc, '-pass', '2', '-c:a', 'aac', '-b:a', '28k', '-ac', '1', '-ar', '22050', '-movflags', '+faststart', out], check=True)
print(out, hms(dur(out)), round(os.path.getsize(out) / 1e6), 'MB')
for it in items: print(it['time'], it['tag'], it['name'])

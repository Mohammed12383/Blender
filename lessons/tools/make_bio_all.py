"""python tools/make_bio_all.py -> videos/all_bio.mp4: a time-index card (all chapter times on frame 0) + all 20 biology videos, with chapters."""
import json, os, subprocess, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = f'{root}/videos'
INTRO = 25.0
LESSONS = [
    ('bio_intro', 0, 'مقدمة', 'كيف تستخدم الدليل'),
    ('bio_u1l1', 1, 'الوحدة 1 · الدرس 1-1', 'الجهاز الدوري'), ('bio_u1l2', 1, 'الوحدة 1 · الدرس 1-2', 'القلب'), ('bio_u1l3', 1, 'الوحدة 1 · الدرس 1-3', 'الأوعية الدموية'),
    ('bio_u1l4', 1, 'الوحدة 1 · الدرس 1-4', 'الدم'), ('bio_u1rev', 1, 'الوحدة 1 · مراجعة', 'المفاتيح والأسئلة'),
    ('bio_u2l1', 2, 'الوحدة 2 · الدرس 2-1', 'تبادل الغازات في الإنسان'), ('bio_u2l2', 2, 'الوحدة 2 · الدرس 2-2', 'تدخين التبغ'), ('bio_u2rev', 2, 'الوحدة 2 · مراجعة', 'المفاتيح والأسئلة'),
    ('bio_u3l1', 3, 'الوحدة 3 · الدرس 3-1', 'التكاثر الجنسي واللاجنسي'), ('bio_u3l2', 3, 'الوحدة 3 · الدرس 3-2', 'الأزهار'), ('bio_u3l3', 3, 'الوحدة 3 · الدرس 3-3', 'المقارنة والأنشطة'),
    ('bio_u3rev', 3, 'الوحدة 3 · مراجعة', 'المفاتيح والأسئلة'),
    ('bio_u4l1', 4, 'الوحدة 4 · الدرس 4-1', 'أعضاء الجهاز التناسلي'), ('bio_u4l2', 4, 'الوحدة 4 · الدرس 4-2', 'الإخصاب وتطور الجنين'), ('bio_u4l3', 4, 'الوحدة 4 · الدرس 4-3', 'دورة الطمث'),
    ('bio_u4l4', 4, 'الوحدة 4 · الدرس 4-4', 'فيروس HIV والإيدز'), ('bio_u4rev', 4, 'الوحدة 4 · مراجعة', 'المفاتيح والأسئلة'),
    ('bio_exam', 0, 'مراجعة أخيرة', 'ليلة الاختبار'), ('bio_terms', 0, 'مراجعة أخيرة', 'المصطلحات العلمية'),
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
js = 'window.LESSON = ' + json.dumps(dict(id='bio_index', theme='bioreview', music='bioreview', label='الفهرس الزمني · الأحياء',
     scenes=[dict(t='toc', len=INTRO, cols=3, top=142, title='مُرشد أحياء العاشر – الكتاب كاملًا', sub='الفهرس الزمني · الفصل الأول · المدة الكلية ' + hms(total), terra='kur_wave_open', items=items)]), ensure_ascii=False) + ';\n'
open(f'{root}/content/bio_index.js', 'w').write(js)
if '--index-only' in sys.argv:
    sys.exit()
subprocess.run([sys.executable, f'{root}/tools/produce.py', 'bio_index', '--crf', '25'], check=True)
idur = dur(f'{V}/bio_index.mp4'); print('intro', idur, 'expected', INTRO)
lst = [f'{V}/bio_index.mp4'] + [f'{V}/{l[0]}.mp4' for l in LESSONS]
cl = f'{root}/out/bio_concat.txt'; mt = f'{root}/out/bio_meta.txt'
open(cl, 'w').write(''.join(f"file '{p}'\n" for p in lst))
meta = ';FFMETADATA1\ntitle=مرشد أحياء العاشر – الكتاب كاملًا\n'
chap = [('الفهرس الزمني', 0, idur)] + [(f'{l[2]}: {l[3]}', s, s + d) for l, s, d in zip(LESSONS, [idur + (s - INTRO) for s in starts], durs)]
for title, a, b in chap:
    meta += f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={int(a * 1000)}\nEND={int(b * 1000)}\ntitle={title}\n'
open(mt, 'w').write(meta)
out = f'{V}/all_bio.mp4'
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', cl, '-i', mt, '-map', '0', '-map_metadata', '1', '-map_chapters', '1', '-c', 'copy', '-movflags', '+faststart', out], check=True)
print(out, hms(dur(out)), round(os.path.getsize(out) / 1e6), 'MB')
for it in items: print(it['time'], it['tag'], it['name'])

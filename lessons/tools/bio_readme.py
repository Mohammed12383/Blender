"""Append/refresh the biology section of lessons/README.md from the produced videos."""
import os, subprocess, re
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = [('bio_intro', 'مقدمة: كيف تستخدم الدليل'), ('bio_u1l1', 'الوحدة 1 · الدرس 1-1: الجهاز الدوري'), ('bio_u1l2', 'الوحدة 1 · الدرس 1-2: القلب'), ('bio_u1l3', 'الوحدة 1 · الدرس 1-3: الأوعية الدموية'),
     ('bio_u1l4', 'الوحدة 1 · الدرس 1-4: الدم'), ('bio_u1rev', 'الوحدة 1 · مفاتيح الحل والفخاخ وأسئلة نهاية الوحدة'), ('bio_u2l1', 'الوحدة 2 · الدرس 2-1: تبادل الغازات في الإنسان'), ('bio_u2l2', 'الوحدة 2 · الدرس 2-2: تدخين التبغ'),
     ('bio_u2rev', 'الوحدة 2 · مفاتيح الحل والفخاخ وأسئلة نهاية الوحدة'), ('bio_u3l1', 'الوحدة 3 · الدرس 3-1: التكاثر اللاجنسي والجنسي'), ('bio_u3l2', 'الوحدة 3 · الدرس 3-2: الأزهار'), ('bio_u3l3', 'الوحدة 3 · الدرس 3-3: المقارنة والأنشطة'),
     ('bio_u3rev', 'الوحدة 3 · مفاتيح الحل والفخاخ وأسئلة نهاية الوحدة'), ('bio_u4l1', 'الوحدة 4 · الدرس 4-1: أعضاء الجهاز التناسلي'), ('bio_u4l2', 'الوحدة 4 · الدرس 4-2: الإخصاب وتطور الجنين'), ('bio_u4l3', 'الوحدة 4 · الدرس 4-3: دورة الطمث'),
     ('bio_u4l4', 'الوحدة 4 · الدرس 4-4: فيروس HIV ومرض الإيدز'), ('bio_u4rev', 'الوحدة 4 · مفاتيح الحل والفخاخ وأسئلة نهاية الوحدة'), ('bio_exam', 'ليلة الاختبار'), ('bio_terms', 'المصطلحات العلمية (كل الوحدات)')]
def dur(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]).decode())

def main():
    rows, tot = [], 0
    for lid, name in V:
        p = f'{root}/videos/{lid}.mp4'
        if not os.path.exists(p):
            continue
        d = dur(p); tot += d
        rows.append(f'| `videos/{lid}.mp4` | {name} | {int(d // 60)}:{int(d % 60):02d} | `narration/{lid}.txt` |')
    sec = ('\n## الأحياء – الصف العاشر (الفصل الأول)\n\n'
           'فيديوهات بنفس الأسلوب لكل دروس دليل الأحياء، مع *نص صوتي* لكل فيديو: كل نص على الشاشة له نسخة منطوقة، ومدة كل مشهد محسوبة على سرعة '
           'قراءة أداة تحويل النص إلى صوت (حوالي 1.95 كلمة/ثانية). المضيفة: *كُريّة* (خلية دم حمراء) و*الدكتورة*.\n\n'
           '| الفيديو | المحتوى | المدة | النص الصوتي |\n|---|---|---|---|\n' + '\n'.join(rows) +
           f'\n\nالمجموع: {len(rows)} فيديو (حوالي {int(tot // 3600)} ساعة و{int(tot % 3600 // 60)} دقيقة).\n\n'
           'طريقة تجهيز الصوت وإرساله في `narration/README.md`. بعد وصول ملفات الصوت:\n'
           '```bash\n.venv/bin/python lessons/tools/voice_sync.py bio_u1l1 path/to/bio_u1l1.mp3   # يطابق المشاهد مع الصوت ويعيد الإنتاج\n```\n')
    p = f'{root}/README.md'
    s = open(p, encoding='utf-8').read()
    s = re.sub(r'\n## الأحياء – الصف العاشر.*', '', s, flags=re.S)
    open(p, 'w', encoding='utf-8').write(s.rstrip('\n') + '\n' + sec)
    print(len(rows), 'videos', round(tot / 60, 1), 'min')


if __name__ == '__main__':
    main()

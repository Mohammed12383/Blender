"""Append/refresh the physics section of lessons/README.md from the produced videos."""
import os, subprocess, re
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = [('phy_u1', 'الوحدة 1 · الشحنة الكهربائية (الدروس 1-1 إلى 1-4)'), ('phy_u2', 'الوحدة 2 · مخططات الدوائر الكهربائية (2-1 و2-2)'), ('phy_u3', 'الوحدة 3 · مخاطر الكهرباء (3-1 و3-2)'),
     ('phy_u4', 'الوحدة 4 · تأثيرات القوى (4-1 إلى 4-5)'), ('phy_u5', 'الوحدة 5 · عزم القوة ومركز الكتلة (5-1 إلى 5-3)'), ('phy_u6', 'الوحدة 6 · الشغل والقدرة (6-1 إلى 6-3)'),
     ('phy_u7', 'الوحدة 7 · الضغط (7-1 و7-2)'), ('phy_u8', 'الوحدة 8 · فيزياء النواة (8-1)'), ('phy_u9', 'الوحدة 9 · النشاط الإشعاعي (9-1 إلى 9-3)'),
     ('phy_u10', 'الوحدة 10 · الاضمحلال الإشعاعي وعمر النصف (10-1 إلى 10-3)'), ('phy_u11', 'الوحدة 11 · احتياطات السلامة (11-1)'), ('phy_review', 'مراجعة سريعة: كل القوانين والوحدات')]


def dur(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]).decode())


def main(full_link=None):
    rows, tot = [], 0
    for lid, name in V:
        p = f'{root}/videos/{lid}.mp4'
        if not os.path.exists(p):
            continue
        d = dur(p); tot += d
        rows.append(f'| `videos/{lid}.mp4` | {name} | {int(d // 60)}:{int(d % 60):02d} | `narration/{lid}.txt` |')
    sec = ('\n## الفيزياء – الصف العاشر (الفصل الأول)\n\n'
           'فيديو لكل وحدة من الوحدات الإحدى عشرة: شرح الدروس بالترتيب، والمصطلحات، والقوانين، وأمثلة محلولة خطوة بخطوة، والأسئلة المتوقعة مع إجاباتها، '
           'ثم فيديو مراجعة لكل القوانين والوحدات والتحويلات. المضيف: *ذرّة* (ذرة بنواة وإلكترونات) و*البروفسور*. '
           'كل نص على الشاشة له نسخة منطوقة (الرموز والوحدات مكتوبة كما تُقرأ)، ومدة كل مشهد محسوبة على سرعة القراءة (حوالي 1.95 كلمة/ثانية).\n\n'
           '| الفيديو | المحتوى | المدة | النص الصوتي |\n|---|---|---|---|\n' + '\n'.join(rows) +
           f'\n\nالمجموع: {len(rows)} فيديو (حوالي {int(tot // 3600)} ساعة و{int(tot % 3600 // 60)} دقيقة).\n\n'
           + (f'الكتاب كاملًا في فيديو واحد مع فهرس زمني في أول لقطة: {full_link}\n\n' if full_link else '') +
           'كل نصوص الفيزياء مجمّعة في `narration/ALL_phy_narration.txt`. بعد تسجيل الصوت:\n'
           '```bash\n.venv/bin/python lessons/tools/voice_sync.py phy_u1 path/to/phy_u1.mp3\n```\n')
    p = f'{root}/README.md'
    s = open(p, encoding='utf-8').read()
    s = re.sub(r'\n## الفيزياء – الصف العاشر.*', '', s, flags=re.S)
    open(p, 'w', encoding='utf-8').write(s.rstrip('\n') + '\n' + sec)
    print(len(rows), 'videos', round(tot / 60, 1), 'min')


if __name__ == '__main__':
    import sys
    main(sys.argv[1] if len(sys.argv) > 1 else None)

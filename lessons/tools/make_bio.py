"""Produce every biology video, then export the narration scripts.
python tools/make_bio.py [id ...]   (default: all, in course order)"""
import os, subprocess, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORDER = ['bio_intro', 'bio_u1l1', 'bio_u1l2', 'bio_u1l3', 'bio_u1l4', 'bio_u1rev', 'bio_u2l1', 'bio_u2l2', 'bio_u2rev', 'bio_u3l1', 'bio_u3l2', 'bio_u3l3', 'bio_u3rev',
         'bio_u4l1', 'bio_u4l2', 'bio_u4l3', 'bio_u4l4', 'bio_u4rev', 'bio_exam', 'bio_terms']
ids = sys.argv[1:] or ORDER
for lid in ids:
    subprocess.run([sys.executable, f'{root}/tools/produce.py', lid, '--crf', '25'], check=True)
    subprocess.run([sys.executable, f'{root}/tools/vo_export.py', lid], check=True)

"""Produce every chemistry video, then export the narration scripts.
python tools/make_chem.py [id ...]   (default: all, in course order)"""
import os, subprocess, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORDER = ['chem_intro', 'chem_u1l1', 'chem_u1l2', 'chem_u1l3', 'chem_u1l4', 'chem_u1rev',
         'chem_u2l1', 'chem_u2l2', 'chem_u2l3', 'chem_u2l4', 'chem_u2rev',
         'chem_u3l1', 'chem_u3l2', 'chem_u3l3', 'chem_u3l4', 'chem_u3l5', 'chem_u3rev',
         'chem_u4l1', 'chem_u4l2', 'chem_u4l3', 'chem_u4rev',
         'chem_laws', 'chem_exam', 'chem_terms']
ids = sys.argv[1:] or ORDER
for lid in ids:
    subprocess.run([sys.executable, f'{root}/tools/produce.py', lid, '--crf', '25'], check=True)
    subprocess.run([sys.executable, f'{root}/tools/vo_export.py', lid], check=True)

"""Produce every physics video, then export the narration scripts.
python tools/make_phy.py [id ...]   (default: all, in course order)"""
import os, subprocess, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORDER = ['phy_u1', 'phy_u2', 'phy_u3', 'phy_u4', 'phy_u5', 'phy_u6', 'phy_u7', 'phy_u8', 'phy_u9', 'phy_u10', 'phy_u11', 'phy_review']
ids = sys.argv[1:] or ORDER
for lid in ids:
    subprocess.run([sys.executable, f'{root}/tools/produce.py', lid, '--crf', '25'], check=True)
    subprocess.run([sys.executable, f'{root}/tools/vo_export.py', lid], check=True)

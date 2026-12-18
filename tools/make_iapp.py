# -*- coding: utf-8 -*-
"""Package an iApp project folder into a .iapp (zip) file."""
import os, sys, zipfile
src, out = sys.argv[1], sys.argv[2]
if os.path.exists(out):
    os.remove(out)
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for dp, dn, fn in os.walk(src):
        for f in fn:
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, src).replace('\\', '/')
            z.write(p, rel)
print(out, os.path.getsize(out))

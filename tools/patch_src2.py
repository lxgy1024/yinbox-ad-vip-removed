# -*- coding: utf-8 -*-
"""Second pass: remove membership purchase UI entry points + TopOn framework reference."""
import os, re, sys
ROOT = sys.argv[1]

screens = ['充值.iyu', '会员.iyu', '限时会员.iyu', '龙珠兑换.iyu',
           '邀请好友.iyu', '支付.iyu', '单次.iyu', '代理.iyu']
pat = re.compile(r'^(\s*)uigo\("(' + '|'.join(re.escape(x) for x in screens) + r')"\)')
changed = []

for dp, dn, fn in os.walk(os.path.join(ROOT, 'src')):
    for f in fn:
        if not f.lower().endswith(('.iyu', '.myu')):
            continue
        p = os.path.join(dp, f)
        with open(p, 'r', encoding='utf-8', newline='') as fh:
            lines = fh.readlines()
        out, hit = [], 0
        for line in lines:
            bare = line.rstrip('\r\n')
            m = pat.match(bare)
            if m and not bare.lstrip().startswith('//'):
                out.append(m.group(1) + '//[会员/充值入口已移除] ' + bare.lstrip() + '\n')
                hit += 1
            else:
                out.append(line)
        if hit:
            with open(p, 'w', encoding='utf-8', newline='') as fh:
                fh.writelines(out)
            changed.append(f'{os.path.relpath(p, ROOT)}: {hit}')

fp = os.path.join(ROOT, 'frame.xml')
if os.path.exists(fp):
    with open(fp, 'r', encoding='utf-8', newline='') as fh:
        old = fh.read()
    if 'TopOn' in old:
        with open(fp, 'w', encoding='utf-8', newline='') as fh:
            fh.write('<id></id><title>广告SDK已剥离</title><permission></permission><manifest></manifest><application></application>')
        changed.append('frame.xml: TopOn 聚合广告 SDK 框架已移除')

print('\n'.join(changed) if changed else '(nothing changed)')
print(f'TOTAL: {len(changed)}')

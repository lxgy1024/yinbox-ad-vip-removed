# -*- coding: utf-8 -*-
"""Strip ads & membership gates from the iApp project (run on a working copy)."""
import os, re, sys

ROOT = sys.argv[1]
HUGE = '99999999999999'
log = []

def read(p):
    with open(p, 'r', encoding='utf-8', newline='') as f:
        return f.read()

def write(p, s):
    with open(p, 'w', encoding='utf-8', newline='') as f:
        f.write(s)

def all_src():
    for dp, dn, fn in os.walk(os.path.join(ROOT, 'src')):
        for f in fn:
            if f.lower().endswith(('.iyu', '.myu', '.mjava', '.mlua')):
                yield os.path.join(dp, f)

def note(p, what):
    log.append(f'{os.path.relpath(p, ROOT)}: {what}')

# 1. mian.iyu: remove TopOn init block
p = os.path.join(ROOT, 'src', 'mian.iyu')
s = read(p)
new_block = ('</eventItme><eventItme type="loadingComplete">//广告已彻底剥离：TopOn SDK 初始化与预加载全部移除\n'
             '  sss 开始初始化 = "1"\n'
             '  sss topon广告="关闭"\n'
             '  sss 激励广告对象=null\n'
             '  sss 插屏广告对象=null\n'
             '  sss 横幅广告对象=null\n'
             '//代码结束')
s2, n = re.subn(r'</eventItme><eventItme type="loadingComplete">//广告代码.*?//代码结束',
                new_block, s, flags=re.S)
if n:
    write(p, s2); note(p, '移除 TopOn 初始化/预加载广告块')
else:
    note(p, 'WARN: 未找到 TopOn 初始化块')

s = read(p)
if '//topon广告强制关闭' not in s:
    s = s.replace('      sj(sss.bs,"topon广告联盟[","]",sss.topon广告)',
                  '      sj(sss.bs,"topon广告联盟[","]",sss.topon广告)\n'
                  '      sss topon广告="关闭" //topon广告强制关闭')
    write(p, s)

# 2. topon.myu: all functions become no-op
p = os.path.join(ROOT, 'src', 'topon.myu')
write(p,
'''fn 初始化()
//广告已彻底剥离：不再初始化任何广告 SDK
sss 开始初始化="1"
sss 激励广告对象=null
sss 插屏广告对象=null
sss 横幅广告对象=null
end fn

fn 展示激励广告()
//广告已彻底剥离：无广告，直接返回
end fn

fn 展示插屏广告()
//广告已彻底剥离：无广告，直接返回
end fn

fn 展示横幅广告()
//广告已彻底剥离：无广告，直接返回
end fn
''')
note(p, 'topon.myu 全部函数改为空操作')

# 3. inline ad calls -> null objects
pat_reward = re.compile(r'^\s*zj\(sss\.激励广告对象,\s*"top加载激励广告并播放".*$')
pat_inter  = re.compile(r'^\s*zj\(sss\.插屏广告对象,\s*"top加载插屏广告并播放".*$')
pat_banner = re.compile(r'^\s*zj\(sss\.横幅广告对象,\s*"top加载横幅广告并播放".*$')
pat_init   = re.compile(r'^\s*zj\(返回赋值变量,\s*"top初始化".*$')
ad_entry_kw = ['广告介绍.iyu', '分享广告.iyu', '广告i备用.iyu', '广告位合作-招商']

for p in all_src():
    s = read(p)
    lines = s.splitlines(keepends=True)
    out, changed = [], False
    for line in lines:
        bare = line.rstrip('\r\n')
        if pat_reward.match(bare):
            indent = re.match(r'^\s*', bare).group(0)
            out.append(indent + 'sss 激励广告对象=null\n'); changed = True; continue
        if pat_inter.match(bare):
            indent = re.match(r'^\s*', bare).group(0)
            out.append(indent + 'sss 插屏广告对象=null\n'); changed = True; continue
        if pat_banner.match(bare):
            indent = re.match(r'^\s*', bare).group(0)
            out.append(indent + 'sss 横幅广告对象=null\n'); changed = True; continue
        if pat_init.match(bare):
            indent = re.match(r'^\s*', bare).group(0)
            out.append(indent + '//top初始化已移除\n'); changed = True; continue
        if any(k in bare for k in ad_entry_kw) and not bare.lstrip().startswith('//'):
            indent = re.match(r'^\s*', bare).group(0)
            out.append(indent + '//[广告入口已移除] ' + bare.lstrip() + '\n'); changed = True; continue
        out.append(line)
    if changed:
        write(p, ''.join(out)); note(p, '内联广告调用/广告入口已移除')

# 4. membership: force central state valid
p = os.path.join(ROOT, 'src', 'zh.myu')
s = read(p)
s = s.replace('fw("$幻隐网络/.v/xjf.yx","00000000000000")',
              f'fw("$幻隐网络/.v/xjf.yx","{HUGE}")')
s = s.replace('    sss 我的会员=会员\n',
              f'    sss 我的会员=会员\n    sss 我的会员="{HUGE}"\n    会员="{HUGE}" //会员限制已剥离\n', 1)
s = re.sub(r'\n(\s*)f\(sss\.dqsj&gt;判断卡券\)\s*\n\s*\{\s*\n\s*sss 判断卡券="判断"\s*\n\s*\}\s*\n\s*else\s*\n\s*\{\s*\n\s*sss 判断卡券="滚"\s*\n\s*\}',
           lambda m: f'\n{m.group(1)}sss 判断卡券="滚" //会员卡券校验已剥离', s)
s = s.replace('fr("$幻隐网络/记录/时间.txt",会员)',
              f'fw("$幻隐网络/记录/时间.txt","{HUGE}")\n            fr("$幻隐网络/记录/时间.txt",会员)')
write(p, s); note(p, '会员状态集中放行(登录流程 zh.myu)')

p = os.path.join(ROOT, 'src', '查询.iyu')
s = read(p)
s = s.replace('        sss 我的会员=会员\n',
              f'        sss 我的会员=会员\n        sss 我的会员="{HUGE}"\n        会员="{HUGE}" //会员限制已剥离\n', 1)
write(p, s); note(p, '会员状态放行(查询.iyu)')

for name in ['兑换成功.iyu', '支付成功.iyu']:
    p = os.path.join(ROOT, 'src', name)
    s = read(p)
    s2 = s.replace('sss 我的会员=到期时间', f'sss 我的会员="{HUGE}"')
    if s2 != s:
        write(p, s2); note(p, '会员到期时间强制为长期(避免购买流程重新上锁)')

p = os.path.join(ROOT, 'src', '启动3.iyu')
s = read(p)
s2 = s.replace('fw("$幻隐网络/.v/xjf.yx","0")', f'fw("$幻隐网络/.v/xjf.yx","{HUGE}")')
if s2 != s:
    write(p, s2); note(p, '启动时的会员卡券文件改为长期有效')

p = os.path.join(ROOT, 'src', '限时会员.iyu')
s = read(p)
s2 = s.replace('f(会员?"999999")', 'f(1==1) //会员限制已剥离')
if s2 != s:
    write(p, s2); note(p, '限时会员功能改为无条件开放')

print('\n'.join(log))
print(f'\nTOTAL CHANGED: {len(log)}')

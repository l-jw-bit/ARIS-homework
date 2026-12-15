#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第二标注者盲标工具生成器（v2，无泄漏）。

与 v1 (make_annotation_tool.py) 的差异（方法论修复）:
  1. 顺序打乱（固定 seed，可复现），不按检索概念分组;
  2. 隐藏真实文件名/目录名（复制为 img_01..36.jpg 中性名），不泄露检索概念;
  3. 导出 CSV 用真实 idx 内部映射，标注者只看到中性编号。

输出:
  assets/corpus/blind/img_XX.jpg             中性命名的 36 张图
  assets/corpus/blind/index_map.json         中性编号 -> (真实 idx, crop_path)
  assets/corpus/blind/annotation_tool_v2.html 盲标界面
"""
import csv
import html
import json
import os
import random
import shutil

BASE = 'assets/corpus'
OUT = os.path.join(BASE, 'blind')
SEED = 20261212  # 固定，记录进文档，保证可复现
CONCEPTS = ['cloud', 'meander', 'winding', 'dragon', 'floral', 'geometric']
CN = {'cloud': '云纹', 'meander': '回纹', 'winding': '缠枝纹',
      'dragon': '龙纹', 'floral': '花卉纹', 'geometric': '几何纹'}

os.makedirs(OUT, exist_ok=True)

# 1) 从第一标注者 sheet 取 idx + crop_path（忽略其标注与检索概念列）
rows = list(csv.DictReader(open(os.path.join(BASE, 'annotation_sheet_liu.csv'),
                                encoding='utf-8')))
items = [(int(r['idx']), r['crop_path']) for r in rows]
assert len(items) == 36, f'expected 36 rows, got {len(items)}'

# 2) 固定 seed 打乱
rng = random.Random(SEED)
order = list(range(len(items)))
rng.shuffle(order)

# 3) 复制为中性名 + 写映射
index_map = {}   # blind_no (1-based str) -> {'idx': int, 'crop_path': str}
for blind_no, orig_i in enumerate(order, start=1):
    idx, crop_path = items[orig_i]
    src = os.path.join(BASE, crop_path)
    dst = os.path.join(OUT, f'img_{blind_no:02d}.jpg')
    shutil.copyfile(src, dst)
    index_map[f'{blind_no:02d}'] = {'idx': idx, 'crop_path': crop_path}

with open(os.path.join(OUT, 'index_map.json'), 'w', encoding='utf-8') as f:
    json.dump({'seed': SEED, 'n': len(items), 'map': index_map},
              f, ensure_ascii=False, indent=2)

# 4) 生成 HTML（打乱顺序、中性编号、无文件名、无概念分组）
cards = []
for blind_no in range(1, len(items) + 1):
    no = f'{blind_no:02d}'
    checks = '\n'.join(
        f'<label><input type="checkbox" class="c c-{c}"> {CN[c]}</label>'
        for c in CONCEPTS)
    cards.append(f'''
    <div class="card" data-no="{no}">
      <img src="img_{no}.jpg" loading="lazy" onerror="this.style.opacity=.25">
      <div class="fname">图 #{blind_no}</div>
      <div class="checks">
        <label class="noise"><input type="checkbox" class="is_noise"> 噪声图/非纹样</label>
        {checks}
      </div>
      <input class="note" placeholder="备注(可空)">
    </div>''')

html_doc = f'''<!DOCTYPE html>
<html lang="zh"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>36 张纹样图盲标（第二标注者）</title>
<style>
  body{{font-family:-apple-system,"PingFang SC",sans-serif;margin:0;background:#f5f5f7;color:#1d1d1f}}
  header{{position:sticky;top:0;background:#fff;border-bottom:1px solid #e5e5ea;padding:12px 20px;z-index:10}}
  header h1{{font-size:18px;margin:0 0 4px}}
  header .meta{{font-size:13px;color:#6e6e73;line-height:1.6}}
  header input.name{{margin:6px 0 0;padding:6px 10px;border:1px solid #d2d2d7;border-radius:8px;width:240px}}
  .wrap{{padding:16px 20px 80px}}
  .grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:14px}}
  .card{{background:#fff;border:1px solid #e5e5ea;border-radius:12px;padding:10px;display:flex;flex-direction:column;gap:8px}}
  .card img{{width:100%;aspect-ratio:1;object-fit:cover;border-radius:8px;background:#eee}}
  .fname{{font-size:11px;color:#6e6e73;line-height:1.3}}
  .checks{{display:flex;flex-wrap:wrap;gap:4px 8px;font-size:12px}}
  .checks label{{display:inline-flex;align-items:center;gap:3px;cursor:pointer}}
  .checks .noise{{background:#fff0f0;border-radius:6px;padding:2px 6px}}
  .checks label:not(.noise){{background:#f2f2f7;border-radius:6px;padding:2px 6px}}
  .note{{border:1px solid #e5e5ea;border-radius:6px;padding:4px 8px;font-size:12px;width:100%;box-sizing:border-box}}
  #bar{{position:fixed;left:0;right:0;bottom:0;background:#fff;border-top:1px solid #e5e5ea;padding:12px 20px;display:flex;gap:12px;align-items:center;z-index:10}}
  #bar .count{{font-size:14px}}
  button{{padding:10px 18px;border:none;border-radius:10px;font-size:15px;cursor:pointer;background:#007aff;color:#fff}}
  button.sec{{background:#f2f2f7;color:#1d1d1f}}
  textarea{{width:100%;height:160px;font-family:ui-monospace,monospace;font-size:11px;margin-top:10px}}
  #out{{display:none;padding:16px 20px}}
</style></head><body>
<header>
  <h1>36 张纹样图盲标（第二标注者）</h1>
  <div class="meta">
    按<b>语义身份</b>标注（判断「这是云纹/回纹/…」依据 motif 语义，不是颜色/纹理/对称），可多选。<br>
    拿不准或明显不是纹样（如鱼、河流、桥、扫描文字页）→ 勾「噪声图/非纹样」。<br>
    顺序已打乱，文件名已隐藏；请独立标注，勿与他人对照。
  </div>
  <div class="meta">标注者：<input class="name" id="annotator" placeholder="你的名字 / 拼音"></div>
</header>
<div class="wrap"><div class="grid">
{''.join(cards)}
</div></div>
<div id="bar">
  <span class="count" id="count">已标 0 / {len(items)}</span>
  <button class="sec" onclick="loadJSON()">载入已存标注</button>
  <button onclick="exportCSV()">导出结果 CSV</button>
</div>
<div id="out"><textarea id="csvout" readonly></textarea></div>
<script>
const CONCEPTS = {json.dumps(CONCEPTS)};
const INDEXMAP = {json.dumps(index_map)};
function cards(){{return [...document.querySelectorAll('.card')];}}
function updateCount(){{
  let n = cards().filter(cd => cd.querySelector('input[type=checkbox]:checked')).length;
  document.getElementById('count').textContent = '已标 ' + n + ' / {len(items)}';
}}
document.querySelectorAll('.card').forEach(cd=>{{
  cd.addEventListener('change', e=>{{
    if(e.target.classList.contains('is_noise')){{
      if(e.target.checked) cd.querySelectorAll('.c').forEach(c=>c.checked=false);
    }} else {{
      if(e.target.checked) cd.querySelector('.is_noise').checked=false;
    }}
    updateCount();
  }});
}});
function exportCSV(){{
  let ann = document.getElementById('annotator').value.trim() || 'annotator2';
  let lines = ['idx,annotator,is_noise,cloud,meander,winding,dragon,floral,geometric,note'];
  cards().forEach(cd=>{{
    let no = cd.dataset.no;
    let idx = INDEXMAP[no].idx;
    let isNoise = cd.querySelector('.is_noise').checked ? '1':'0';
    let vals = CONCEPTS.map(c=> cd.querySelector('.c-'+c).checked ? '1':'0');
    let note = cd.querySelector('.note').value.trim().replace(/,/g,'，');
    lines.push([idx, ann, isNoise, ...vals, note].join(','));
  }});
  let txt = lines.join('\\n');
  let ta = document.getElementById('csvout'); ta.value = txt;
  document.getElementById('out').style.display='block';
  let blob = new Blob([txt],{{type:'text/csv;charset=utf-8'}});
  let a = document.createElement('a'); a.href=URL.createObjectURL(blob);
  a.download = 'annotation_sheet_' + ann + '.csv'; a.click();
  alert('已导出 ' + lines.length + ' 行。请把下载的 CSV 文件发回（或复制下方文本框内容）。');
}}
function loadJSON(){{
  let s = prompt('粘贴之前导出的 CSV 内容：');
  if(!s) return;
  let lines = s.trim().split(/\\r?\\n/).slice(1);
  let map = {{}};
  lines.forEach(l=>{{ let p=l.split(','); if(p.length>1) map[p[0]]=p; }});
  cards().forEach(cd=>{{
    let r = map[String(INDEXMAP[cd.dataset.no].idx)]; if(!r) return;
    cd.querySelector('.is_noise').checked = r[2]==='1';
    CONCEPTS.forEach((c,i)=>{{ cd.querySelector('.c-'+c).checked = r[3+i]==='1'; }});
    if(r.length>9) cd.querySelector('.note').value = r[9];
  }});
  updateCount();
}}
</script></body></html>'''

with open(os.path.join(OUT, 'annotation_tool_v2.html'), 'w', encoding='utf-8') as f:
    f.write(html_doc)

print('盲标工具已生成: assets/corpus/blind/annotation_tool_v2.html')
print('图片数:', len(items), '| 打乱 seed:', SEED)
print('映射文件: assets/corpus/blind/index_map.json')

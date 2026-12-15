#!/usr/bin/env python3
"""生成本地可视化标注工具 assets/corpus/annotation_tool.html"""
import csv, html, os

rows = list(csv.DictReader(open('assets/corpus/annotation_sheet.csv')))
concepts = ['cloud','meander','winding','dragon','floral','geometric']
cn = {'cloud':'云纹','meander':'回纹','winding':'缠枝纹','dragon':'龙纹','floral':'花卉纹','geometric':'几何纹'}

groups = {c: [] for c in concepts}
for r in rows:
    groups[r['ref_retrieval_concept(勿据此作答)']].append(r)

refs_map = {r['idx']: r['ref_retrieval_concept(勿据此作答)'] for r in rows}

body = []
for c in concepts:
    gc = ''.join([
        f'''
        <div class="card" data-idx="{r['idx']}" data-path="{html.escape(r['crop_path'])}">
          <img src="{html.escape(r['crop_path'])}" loading="lazy" onerror="this.style.opacity=.25">
          <div class="fname">{html.escape(os.path.basename(r['crop_path']))}</div>
          <div class="checks">
            <label class="noise"><input type="checkbox" class="is_noise"> 噪声图</label>
            {''.join(f'<label><input type="checkbox" class="c c-{cc}"> {cn[cc]}</label>' for cc in concepts)}
          </div>
          <input class="note" placeholder="备注(可空)">
        </div>''' for r in groups[c]
    ])
    body.append(f'<div class="group"><h2>{cn[c]}（{c}）</h2><div class="grid">{gc}</div></div>')

final = f'''<!DOCTYPE html>
<html lang="zh"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>36 张纹样 crop 标注</title>
<style>
  body{{font-family:-apple-system,"PingFang SC",sans-serif;margin:0;background:#f5f5f7;color:#1d1d1f}}
  header{{position:sticky;top:0;background:#fff;border-bottom:1px solid #e5e5ea;padding:12px 20px;z-index:10}}
  header h1{{font-size:18px;margin:0 0 4px}}
  header .meta{{font-size:13px;color:#6e6e73}}
  header input.name{{margin:6px 0 0;padding:6px 10px;border:1px solid #d2d2d7;border-radius:8px;width:240px}}
  .wrap{{padding:16px 20px 80px}}
  .group{{margin:18px 0}}
  .group h2{{font-size:15px;margin:8px 0;padding-left:4px}}
  .grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:14px}}
  .card{{background:#fff;border:1px solid #e5e5ea;border-radius:12px;padding:10px;display:flex;flex-direction:column;gap:8px}}
  .card img{{width:100%;aspect-ratio:1;object-fit:cover;border-radius:8px;background:#eee}}
  .fname{{font-size:11px;color:#6e6e73;word-break:break-all;line-height:1.3}}
  .checks{{display:flex;flex-wrap:wrap;gap:4px 8px;font-size:12px}}
  .checks label{{display:inline-flex;align-items:center;gap:3px;cursor:pointer}}
  .checks .noise{{background:#fff0f0;border-radius:6px;padding:2px 6px}}
  .checks label:not(.noise){{background:#f2f2f7;border-radius:6px;padding:2px 6px}}
  .note{{border:1px solid #e5e5ea;border-radius:6px;padding:4px 8px;font-size:12px;width:100%;box-sizing:border-box}}
  #bar{{position:fixed;left:0;right:0;bottom:0;background:#fff;border-top:1px solid #e5e5ea;padding:12px 20px;display:flex;gap:12px;align-items:center;z-index:10}}
  #bar .count{{font-size:14px}}
  button{{padding:10px 18px;border:none;border-radius:10px;font-size:15px;cursor:pointer;background:#007aff;color:#fff}}
  button.sec{{background:#f2f2f7;color:#1d1d1f}}
  textarea{{width:100%;height:140px;font-family:ui-monospace,monospace;font-size:11px;margin-top:10px}}
  #out{{display:none;padding:16px 20px}}
</style></head><body>
<header>
  <h1>36 张中文纹样 crop 标注</h1>
  <div class="meta">按<b>语义身份</b>标注（不是颜色/纹理/对称），可多选；拿不准或非纹样（鱼/河流/桥/扫描文字）→ 勾「噪声图」。</div>
  <div class="meta">标注者：<input class="name" id="annotator" placeholder="你的名字 / 拼音"></div>
</header>
<div class="wrap">
{''.join(body)}
</div>
<div id="bar">
  <span class="count" id="count">已标 0 / 36</span>
  <button class="sec" onclick="loadJSON()">载入已存标注</button>
  <button onclick="exportCSV()">导出结果 CSV</button>
</div>
<div id="out"><textarea id="csvout" readonly></textarea></div>
<script>
const CONCEPTS = {concepts};
const REFS = {refs_map};
function cards(){{return [...document.querySelectorAll('.card')];}}
function updateCount(){{
  let n = cards().filter(cd => cd.querySelector('input[type=checkbox]:checked')).length;
  document.getElementById('count').textContent = '已标 ' + n + ' / 36';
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
  let ann = document.getElementById('annotator').value.trim() || 'annotator1';
  let lines = ['idx,crop_path,ref_retrieval_concept(勿据此作答),annotator,is_noise,cloud,meander,winding,dragon,floral,geometric,note'];
  cards().forEach(cd=>{{
    let idx = cd.dataset.idx, path = cd.dataset.path;
    let isNoise = cd.querySelector('.is_noise').checked ? '1':'0';
    let vals = CONCEPTS.map(c=> cd.querySelector('.c-'+c).checked ? '1':'0');
    let note = cd.querySelector('.note').value.trim().replace(/,/g,'，');
    lines.push([idx, path, REFS[idx], ann, isNoise, ...vals, note].join(','));
  }});
  let txt = lines.join('\\n');
  let ta = document.getElementById('csvout'); ta.value = txt;
  document.getElementById('out').style.display='block';
  let blob = new Blob([txt],{{type:'text/csv;charset=utf-8'}});
  let a = document.createElement('a'); a.href=URL.createObjectURL(blob);
  a.download = 'annotation_sheet_' + ann + '.csv'; a.click();
  alert('已导出。请把下载的 CSV 发给我，或把下方文本框内容复制给我。');
}}
function loadJSON(){{
  let s = prompt('粘贴之前导出的 CSV 内容：');
  if(!s) return;
  let lines = s.trim().split(/\\r?\\n/).slice(1);
  let map = {{}};
  lines.forEach(l=>{{ let p=l.split(','); if(p.length>1) map[p[0]]=p; }});
  cards().forEach(cd=>{{
    let r = map[cd.dataset.idx]; if(!r) return;
    cd.querySelector('.is_noise').checked = r[4]==='1';
    CONCEPTS.forEach((c,i)=>{{ cd.querySelector('.c-'+c).checked = r[5+i]==='1'; }});
    if(r.length>11) cd.querySelector('.note').value = r[11];
  }});
  updateCount();
}}
</script></body></html>'''

open('assets/corpus/annotation_tool.html', 'w').write(final)
print('生成成功: assets/corpus/annotation_tool.html')
print('crop 数:', len(rows), '| 概念:', len(concepts))

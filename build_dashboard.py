"""Embed generated data into a standalone dashboard; no server or CDN required."""
import argparse
import json
from pathlib import Path

def build(input_path, output_path):
    root=Path(__file__).parent
    payload=json.loads(Path(input_path).read_text(encoding='utf-8'))
    safe=json.dumps(payload,ensure_ascii=True).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    html=(root/'dashboard/template.html').read_text(encoding='utf-8')
    html=html.replace('/*STYLE*/',(root/'dashboard/style.css').read_text(encoding='utf-8'))
    html=html.replace('/*SCRIPT*/',(root/'dashboard/app.js').read_text(encoding='utf-8')).replace('/*DATA*/',safe)
    target=Path(output_path); target.parent.mkdir(parents=True,exist_ok=True); target.write_text(html,encoding='utf-8')
    print(f'Built {target} ({payload["provenance"]["mode"]})')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--input',default='output/dashboard.json');p.add_argument('--out',default='docs/index.html')
    args=p.parse_args();build(args.input,args.out)

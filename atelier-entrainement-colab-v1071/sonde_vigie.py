import json
import pathlib
import subprocess

OUT = pathlib.Path('/content/triade-out')
d = {}
d['marqueurs'] = sorted(p.name for p in OUT.iterdir()) if OUT.exists() else []
d['rouge'] = [m for m in d['marqueurs'] if m.endswith('ROUGE')]
j = pathlib.Path('/content/lanceur.log')
d['journal'] = j.read_text(errors='replace').splitlines()[-6:] if j.exists() else []
g = subprocess.run(['nvidia-smi', '--query-gpu=memory.used,utilization.gpu',
                    '--format=csv,noheader,nounits'], capture_output=True, text=True)
d['gpu'] = g.stdout.strip()
print('VIGIE-JSON:' + json.dumps(d, ensure_ascii=False))

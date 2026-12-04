"""Portable Norwegian speech using a bundled engine; no Windows voice required."""
import json
import os
from pathlib import Path
import subprocess


def synthesize(text):
    cache=Path(os.environ['SKRIVI_CACHE_DIR'])
    speech=cache/'speech'
    model=json.loads((speech/'model.json').read_text(encoding='utf-8'))
    result=subprocess.run([str(speech/'runtime/SkriviWorker.exe'),str(Path(__file__).with_name('piper_host.py'))],
        input=json.dumps({'text':text,'model':str(speech/'model'/model['files'][0]['path'])})+'\n',
        capture_output=True,text=True,encoding='utf-8',timeout=90,creationflags=subprocess.CREATE_NO_WINDOW)
    if result.returncode:raise RuntimeError('Den portable stemmen kunne ikke startes.')
    return json.loads(result.stdout)

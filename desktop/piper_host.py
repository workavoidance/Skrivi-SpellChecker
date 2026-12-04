"""Run inside the existing frozen Piper host. Audio stays in memory."""
import base64
import io
import json
import sys
import wave
from pathlib import Path
from piper import PiperVoice, SynthesisConfig

request=json.loads(sys.stdin.readline())
text=request['text']
if not isinstance(text,str) or not 0<len(text)<=800:raise ValueError('Invalid speech text length')
voice=PiperVoice.load(Path(request['model']),use_cuda=False)
audio=io.BytesIO()
with wave.open(audio,'wb') as stream:
    voice.synthesize_wav(text,stream,syn_config=SynthesisConfig())
print(json.dumps({'audio':base64.b64encode(audio.getvalue()).decode('ascii'),'voice':'Talesyntese','local':True}))

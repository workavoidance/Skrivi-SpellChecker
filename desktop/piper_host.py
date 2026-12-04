"""Run inside the existing frozen Piper host. Audio stays in memory."""
import base64
import io
import json
import os
import sys
import wave
from pathlib import Path
from piper import PiperVoice, SynthesisConfig

def native_speech_path(path):
    """eSpeak's Windows file API requires an ASCII path; use an existing short name."""
    path = str(path)
    if os.name != 'nt' or path.isascii():
        return path
    import ctypes
    buffer = ctypes.create_unicode_buffer(32768)
    length = ctypes.windll.kernel32.GetShortPathNameW(path, buffer, len(buffer))
    if not length or length >= len(buffer) or not buffer.value.isascii():
        raise ValueError('Move this app to a folder with English letters, such as D:/Skrivi, so the speech engine can read its data.')
    return buffer.value


request=json.loads(sys.stdin.readline())
text=request['text']
if not isinstance(text,str) or not 0<len(text)<=800:raise ValueError('Invalid speech text length')
from piper.voice import ESPEAK_DATA_DIR
voice=PiperVoice.load(Path(request['model']),use_cuda=False,espeak_data_dir=native_speech_path(ESPEAK_DATA_DIR))
audio=io.BytesIO()
with wave.open(audio,'wb') as stream:
    voice.synthesize_wav(text,stream,syn_config=SynthesisConfig())
print(json.dumps({'audio':base64.b64encode(audio.getvalue()).decode('ascii'),'voice':'Talesyntese','local':True}))

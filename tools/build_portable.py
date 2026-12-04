"""Local portable Rett prototype. Copy only explicit public engine assets, never user writing."""
import argparse
import json
from pathlib import Path
import shutil
import sys
from portable_support import build_gui, copy_file, copy_tree, revision, seal
from build_desktop import ENGINE

ROOT=Path(__file__).resolve().parents[1]

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--cache',type=Path,required=True)
    parser.add_argument('--python-base',type=Path,required=True)
    parser.add_argument('--speech-library',type=Path,required=True)
    parser.add_argument('--speech-source',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();output=args.output.resolve()
    if output.exists():raise FileExistsError(output)
    commit=revision(ROOT)
    stage=ROOT/'build/portable-payload';receipts={}
    for folder,names in [('desktop',('worker.py','portable_speech.py','piper_host.py')),('tools',('soft_hyphen_policy.py','hyphen_policy.py')),('sandbox/norwegian',ENGINE)]:
        for name in names:copy_file(ROOT/folder/name,stage/folder/name,receipts)
    from PySide6.QtWidgets import QApplication
    sys.path.insert(0,str(ROOT/'desktop'))
    from main import icon
    app=QApplication([])
    icon_path=ROOT/'build/portable-rett.ico'
    if not icon().pixmap(256,256).save(str(icon_path)):raise RuntimeError('Icon export failed')
    extra=['--paths',str(ROOT/'desktop')]
    for folder in ('desktop','tools','sandbox'):extra+=['--add-data',str(stage/folder)+';'+folder]
    gui=build_gui(ROOT,'SkriviRett',ROOT/'desktop/main.py',extra,icon_path)
    shutil.copytree(gui,output)
    # A complete base interpreter with an isolated path file replaces the non-movable venv.
    runtime=output/'data/runtime/python'
    for name in ('python.exe','pythonw.exe','python3.dll','python312.dll','vcruntime140.dll','vcruntime140_1.dll','LICENSE.txt'):
        copy_file(args.python_base/name,runtime/name,receipts)
    copy_tree(args.python_base/'DLLs',runtime/'DLLs',receipts,ignore=('__pycache__',))
    copy_tree(args.python_base/'Lib',runtime/'Lib',receipts,ignore=('site-packages','__pycache__','test','tests','idlelib','tkinter','ensurepip'))
    copy_tree(args.cache/'runtime/norwegian-py312-v1/Lib/site-packages',runtime/'Lib/site-packages',receipts,ignore=('__pycache__','pip','pip-25.0.1.dist-info'))
    (runtime/'python312._pth').write_text('.\nDLLs\nLib\nLib/site-packages\n',encoding='ascii')
    for folder in ('models/norbert3-small-f84759ddd3e6','models/bokmal-lexicon-32b006a2c22a'):
        copy_tree(args.cache/folder,output/'data'/folder,receipts,ignore=('__pycache__',))
    for name in ('ordbank.sqlite3','help-baseforms.sqlite3','manifest.json'):
        copy_file(args.cache/'lexical/ordbank-20220201'/name,output/'data/lexical/ordbank-20220201'/name,receipts)
    copy_file(args.cache/'lexical/bokmaal/dictionary.sqlite3',output/'data/lexical/bokmaal/dictionary.sqlite3',receipts)
    copy_tree(args.cache/'runtime/nuspell-5.1.8-msys2-v1/ucrt64',output/'data/runtime/nuspell-5.1.8-msys2-v1/ucrt64',receipts)
    copy_file(args.cache/'runtime/nuspell-5.1.8-msys2-v1/receipt.json',output/'data/runtime/nuspell-5.1.8-msys2-v1/receipt.json',receipts)
    model=next(m for m in json.loads((args.speech_source/'models.json').read_text(encoding='utf-8')) if m['id']=='piper-talesyntese')
    from portable_support import digest
    for item in model['files']:
        source=args.speech_library/'models/piper-talesyntese'/item['path']
        if digest(source)!=item['sha256']:raise RuntimeError('Speech model verification failed')
        copy_file(source,output/'data/speech/model'/item['path'],receipts)
    (output/'data/speech/model.json').write_text(json.dumps(model,indent=2),encoding='utf-8')
    copy_tree(args.speech_library/'runtimes/python-engine-signed-v1',output/'data/speech/runtime',receipts)
    copy_tree(args.speech_source/'licenses',output/'licenses/speech',receipts)
    copy_file(args.speech_source/'docs/SOURCES.md',output/'licenses/speech/SOURCES.md',receipts)
    # Personal words, preferences, logs, corpora, old experiments and reference audio are excluded.
    copy_tree(ROOT/'desktop/licenses',output/'licenses',receipts)
    for folder in ('desktop','sandbox/norwegian','tools'):
        source=stage/folder if (stage/folder).exists() else ROOT/folder
        copy_tree(source,output/'source'/folder,receipts,ignore=('__pycache__',))
    for name in ('main.py','review.py','theme.py'):copy_file(ROOT/'desktop'/name,output/'source/desktop'/name,receipts)
    shutil.copy2(ROOT/'LICENSE',output/'LICENSE')
    shutil.copy2(ROOT/'desktop/THIRD_PARTY_NOTICES.md',output/'THIRD_PARTY_NOTICES.md')
    shutil.copy2(ROOT/'docs/PORTABLE.md',output/'READ-ME.md')
    seal(ROOT,output,commit,receipts,'Skrivi Rett')

if __name__=='__main__':main()

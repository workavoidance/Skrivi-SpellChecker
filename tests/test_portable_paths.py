import importlib.util
import os
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]


def test_portable_preferences_and_worker_ignore_host_cache(tmp_path,monkeypatch):
    pytest=__import__('pytest')
    pytest.importorskip('PySide6')
    bundle=tmp_path/'USB ø folder';bundle.mkdir();(bundle/'portable.flag').touch()
    monkeypatch.setattr(sys,'frozen',True,raising=False)
    monkeypatch.setattr(sys,'executable',str(bundle/'SkriviRett.exe'))
    monkeypatch.setenv('SKRIVI_CACHE_DIR',str(tmp_path/'host'))
    monkeypatch.setenv('PYTHONDONTWRITEBYTECODE','1')
    monkeypatch.syspath_prepend(str(ROOT/'desktop'))
    spec=importlib.util.spec_from_file_location('rett_portable_test',ROOT/'desktop/main.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    assert module.PORTABLE
    assert module.CACHE==bundle/'data'
    assert module.RUNTIME==bundle/'data/runtime/python/python.exe'
    assert os.environ['SKRIVI_CACHE_DIR']==str(bundle/'data')
    assert not (tmp_path/'host').exists()

"""Local build helpers. Inputs are read-only; outputs must be new directories."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def revision(root):
    command = ["git", "-c", "safe.directory="+root.as_posix(), "-C", str(root)]
    if subprocess.check_output(command+["status", "--porcelain"], text=True).strip():
        raise RuntimeError("Commit source changes before building a recorded portable package.")
    return subprocess.check_output(command+["rev-parse", "HEAD"], text=True).strip()


def build_gui(root, name, entry, extra, icon=None):
    env = dict(os.environ)
    env.pop("PYTHONPATH", None)
    env.pop("PYTHONHOME", None)
    env["PATH"] = os.environ["WINDIR"]+"/System32;"+os.environ["WINDIR"]+";"+str(Path(sys.executable).parent)
    command = [sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--onedir", "--windowed",
               "--name", name, "--distpath", str(root/"build/portable-gui"),
               "--workpath", str(root/"build/portable-freeze"), "--specpath", str(root/"build")]
    if icon: command += ["--icon", str(icon)]
    subprocess.run(command+extra+[str(entry)], cwd=root, env=env, check=True)
    return root/"build/portable-gui"/name


def copy_file(source, destination, receipts):
    source, destination = Path(source), Path(destination)
    before = digest(source)
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)
    if digest(destination) != before: raise RuntimeError("Copy verification failed: "+str(source))
    receipts[str(source)] = before


def copy_tree(source, destination, receipts, ignore=()):
    source = Path(source)
    if not source.is_dir(): raise FileNotFoundError(source)
    for path in source.rglob("*"):
        relative = path.relative_to(source)
        if any(part in ignore for part in relative.parts): continue
        if path.is_file(): copy_file(path, Path(destination)/relative, receipts)


def copy_build_licenses(output):
    """Retain interpreter and wheel license texts alongside the replaceable libraries."""
    destination = output / "licenses" / "build-dependencies"
    destination.mkdir(parents=True, exist_ok=True)
    python_license = Path(sys.base_prefix) / "LICENSE.txt"
    if python_license.is_file():
        shutil.copy2(python_license, destination / "Python-LICENSE.txt")
    site = Path(sys.prefix) / "Lib" / "site-packages"
    for metadata in site.glob("*.dist-info"):
        for source in metadata.rglob("*"):
            if source.is_file() and any(word in source.name.lower() for word in ("license", "copying", "notice")):
                target = destination / metadata.name / source.relative_to(metadata)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target)


def seal(root, output, commit, receipts, name):
    copy_build_licenses(output)
    (output/"portable.flag").write_text("Skrivi portable folder schema 1\n", encoding="utf-8")
    for source, expected in receipts.items():
        if digest(source) != expected: raise RuntimeError("Source changed during packaging: "+source)
    manifest = {"application": name, "source_commit": commit, "portable_schema": 1,
                "build_python": sys.version, "files": {}}
    for path in sorted(output.rglob("*")):
        if path.is_file(): manifest["files"][path.relative_to(output).as_posix()] = digest(path)
    (output/"package.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    evidence = root/"build/portable-evidence"
    evidence.mkdir(parents=True, exist_ok=True)
    (evidence/"source-hashes.json").write_text(json.dumps(receipts, indent=2), encoding="utf-8")
    freeze = subprocess.check_output([sys.executable, "-m", "pip", "freeze"], text=True)
    (evidence/"build-environment.txt").write_text(freeze, encoding="utf-8")
    print(json.dumps({"output": str(output), "commit": commit, "files": len(manifest["files"])}), flush=True)

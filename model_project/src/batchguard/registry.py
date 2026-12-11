"""A file-based model registry: immutable versions and one pointer to production."""
import json
from pathlib import Path

import joblib

ROOT = Path(__file__).resolve().parents[2] / "models"


def _index(root: Path) -> dict:
    path = root / "registry.json"
    return json.loads(path.read_text()) if path.exists() else {"versions": [], "history": []}


def _save(root: Path, index: dict) -> None:
    tmp = root / "registry.json.tmp"
    tmp.write_text(json.dumps(index, indent=2))
    tmp.replace(root / "registry.json")


def register(model, metadata: dict, root: Path = ROOT) -> str:
    root.mkdir(parents=True, exist_ok=True)
    index = _index(root)
    version = f"v{len(index['versions']) + 1:03d}"
    folder = root / version
    folder.mkdir()
    joblib.dump(model, folder / "model.joblib")
    (folder / "metadata.json").write_text(json.dumps({"version": version, **metadata}, indent=2))
    index["versions"].append(version)
    _save(root, index)
    return version


def promote(version: str, root: Path = ROOT) -> None:
    index = _index(root)
    if version not in index["versions"]:
        raise ValueError(f"unknown version: {version}")
    index["history"].append(version)
    _save(root, index)


def rollback(root: Path = ROOT) -> str:
    """Return production to the version it pointed to before the last promotion."""
    index = _index(root)
    if len(index["history"]) < 2:
        raise ValueError("no earlier production version")
    index["history"].pop()
    _save(root, index)
    return index["history"][-1]


def production_version(root: Path = ROOT) -> str | None:
    history = _index(root)["history"]
    return history[-1] if history else None


def load_production(root: Path = ROOT):
    version = production_version(root)
    if version is None:
        raise FileNotFoundError("no production model: run 'python -m batchguard.train'")
    folder = root / version
    return joblib.load(folder / "model.joblib"), json.loads((folder / "metadata.json").read_text())


if __name__ == "__main__":
    import sys

    if sys.argv[1:] == ["rollback"]:
        print("production is now", rollback())
    else:
        print("production:", production_version())

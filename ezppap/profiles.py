import json
import os
from pathlib import Path
from .recognition import validate_mapping

class Profiles:
    def __init__(self, root=None):
        self.root = Path(root or Path.home() / ".ezppap" / "profiles").resolve()
        checkout = Path(__file__).resolve().parents[1]
        if self.root == checkout or checkout in self.root.parents or any((p / ".git").exists() for p in (self.root, *self.root.parents)):
            raise ValueError("Template profiles must be outside repository checkouts.")
        self.root.mkdir(parents=True, exist_ok=True)
    def load(self, report):
        path = self.root / (report["fingerprint"] + ".json")
        if not path.exists():
            return None
        return validate_mapping(report, json.loads(path.read_text(encoding="utf-8"))["mapping"])
    def save(self, report, mapping):
        mapping = validate_mapping(report, mapping)
        path = self.root / (report["fingerprint"] + ".json")
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps({"version": 1, "mapping": mapping}, indent=2), encoding="utf-8")
        os.replace(tmp, path)
        return mapping

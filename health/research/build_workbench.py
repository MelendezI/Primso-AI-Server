#!/usr/bin/env python3

import json
import os
from pathlib import Path

os.umask(0o077)

ROOT = Path(__file__).resolve().parent

DATA = Path("/srv/ai-data/research/dark-data")

template = (
    ROOT / "templates/workbench.html"
).read_text(encoding="utf-8")

payload = json.loads(
    (DATA / "workbench_data.json").read_text()
)

encoded = json.dumps(payload).replace("<", "\\u003c")

if template.count("__WORKBENCH_DATA__") != 1:
    raise ValueError("Invalid template data placeholder.")

html = template.replace("__WORKBENCH_DATA__", encoded)

output = DATA / "DD-VIZ-002.html"

output.write_text(html, encoding="utf-8")
output.chmod(0o600)

print("PRISMO - DARK DATA RESEARCH WORKBENCH")
print(f"Research cases: {len(payload['cases'])}")
print(f"Output: {output}")
print("Database changes: None")

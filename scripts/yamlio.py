"""Tiny YAML helpers: parse via Ruby (built in on macOS), emit a predictable YAML subset.

Strings are always double-quoted with JSON escapes, which YAML accepts, so the
output needs no third-party YAML library.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def load(path):
    out = subprocess.run(
        ["ruby", "-Eutf-8:utf-8", os.path.join(HERE, "yaml2json.rb"), path],
        check=True, capture_output=True, text=True, env={**os.environ, "LANG": "en_US.UTF-8"},
    )
    return json.loads(out.stdout)


def _scalar(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return str(v)
    if v is None:
        return '""'
    return json.dumps(str(v), ensure_ascii=False)


def dump(obj, indent=0):
    pad = "  " * indent
    lines = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(v, (dict, list)) and v:
                lines.append(f"{pad}{k}:")
                lines.append(dump(v, indent + 1))
            elif isinstance(v, (dict, list)):
                lines.append(f"{pad}{k}: {'{}' if isinstance(v, dict) else '[]'}")
            else:
                lines.append(f"{pad}{k}: {_scalar(v)}")
    elif isinstance(obj, list):
        for v in obj:
            if isinstance(v, dict) and v:
                sub = dump(v, indent + 1).split("\n")
                first = sub[0].lstrip()
                lines.append(f"{pad}- {first}")
                lines.extend(sub[1:])
            elif isinstance(v, list):
                lines.append(f"{pad}-")
                lines.append(dump(v, indent + 1))
            else:
                lines.append(f"{pad}- {_scalar(v)}")
    return "\n".join(lines)


if __name__ == "__main__":
    print(dump(load(sys.argv[1])))

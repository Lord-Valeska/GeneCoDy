"""Validation and local training receipts."""

import hashlib
import json


def need(ok, message):
    if not bool(ok):
        raise RuntimeError(message)


def sha(p):
    with open(p, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def dump(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def emit(directory, key, data):
    with (directory / (key + ".jsonl")).open("a") as stream:
        stream.write(json.dumps(data, allow_nan=False) + "\n")


def param_hash(named):
    h = hashlib.sha256()
    for n, p in named:
        h.update(n.encode() + b"\0")
        h.update(p.detach().cpu().contiguous().numpy().tobytes())
    return h.hexdigest()

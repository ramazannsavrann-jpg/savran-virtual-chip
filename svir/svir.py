"""SVIR tools: validate a description and expand its search space into concrete variants."""

from __future__ import annotations

import copy
import itertools
import json
import os
import sys

import jsonschema
import yaml

SCHEMA_PATH = os.path.join(os.path.dirname(__file__), "schema", "svir-v0.schema.json")


def load(path: str) -> dict:
    with open(path) as fh:
        doc = yaml.safe_load(fh)
    validate(doc)
    return doc


def validate(doc: dict) -> None:
    with open(SCHEMA_PATH) as fh:
        jsonschema.validate(doc, json.load(fh))


def expand(doc: dict) -> list[dict]:
    """Cartesian product of search_space; each variant gets its params applied to every unit."""
    space = doc.get("search_space", {})
    if not space:
        return [copy.deepcopy(doc)]
    names = sorted(space)
    variants = []
    for values in itertools.product(*(space[n] for n in names)):
        v = copy.deepcopy(doc)
        chosen = dict(zip(names, values))
        for unit in v["processing_units"]:
            unit.setdefault("params", {})
            for k, val in chosen.items():
                if k in unit["params"]:
                    unit["params"][k] = val
        v["name"] = doc["name"] + "--" + "-".join(f"{k.lower()}{val}" for k, val in chosen.items())
        v.pop("search_space", None)
        validate(v)
        variants.append(v)
    return variants


if __name__ == "__main__":
    d = load(sys.argv[1])
    for v in expand(d):
        print(v["name"])

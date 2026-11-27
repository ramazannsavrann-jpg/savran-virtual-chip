import os
import sys

import jsonschema
import pytest

sys.path.insert(0, os.path.dirname(__file__))
import svir  # noqa: E402

EXAMPLE = os.path.join(os.path.dirname(__file__), "examples", "sha256-compression-iterative.yaml")


def test_example_is_valid():
    svir.load(EXAMPLE)


def test_expand_gives_one_variant_per_unroll():
    variants = svir.expand(svir.load(EXAMPLE))
    unrolls = [v["processing_units"][0]["params"]["UNROLL"] for v in variants]
    assert unrolls == [1, 2, 4, 8, 16, 32, 64]
    assert len({v["name"] for v in variants}) == 7


def test_schema_rejects_unknown_family():
    doc = svir.load(EXAMPLE)
    doc["family"] = "magic"
    with pytest.raises(jsonschema.ValidationError):
        svir.validate(doc)

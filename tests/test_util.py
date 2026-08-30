import pytest

from studio.util import extract_json


def test_extract_json_plain():
    assert extract_json('{"a": 1}') == {"a": 1}


def test_extract_json_fenced():
    text = 'Here is your answer:\n```json\n{"a": 1, "b": [1, 2]}\n```\nThanks!'
    assert extract_json(text) == {"a": 1, "b": [1, 2]}


def test_extract_json_prose_wrapped_object():
    text = 'Sure, here you go: {"a": 1} — hope that helps.'
    assert extract_json(text) == {"a": 1}


def test_extract_json_array():
    text = "results: [1, 2, 3] done"
    assert extract_json(text) == [1, 2, 3]


def test_extract_json_failure():
    with pytest.raises(ValueError):
        extract_json("no json here at all")

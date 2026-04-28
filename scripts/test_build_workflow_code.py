"""Tests for build-workflow-code.py highlight parser."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import importlib.util

spec = importlib.util.spec_from_file_location("bwc", Path(__file__).parent / "build-workflow-code.py")
bwc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bwc)


def test_parse_highlights_single_block():
    src = """def f():
    pass
    # step:foo
    a = 1
    b = 2
    # /step:foo
    return None
"""
    h = bwc.parse_highlights(src)
    assert h == {"foo": [3, 6]}


def test_parse_highlights_two_blocks():
    src = """# step:a
1
# /step:a
2
# step:b
3
# /step:b
"""
    h = bwc.parse_highlights(src)
    assert h == {"a": [1, 3], "b": [5, 7]}


def test_parse_highlights_no_markers():
    assert bwc.parse_highlights("just code\nno markers\n") == {}


def test_parse_highlights_unclosed_block():
    src = "# step:foo\n1\n2\n"
    assert bwc.parse_highlights(src) == {}  # unclosed = excluded


if __name__ == "__main__":
    test_parse_highlights_single_block()
    test_parse_highlights_two_blocks()
    test_parse_highlights_no_markers()
    test_parse_highlights_unclosed_block()
    print("all tests passed")

from pathlib import Path

import pytest

from parser import WARNING_RE, parse_warnings, write_csv


# ---------- regex behaviour ----------

def test_matches_standard_warning():
    m = WARNING_RE.match(
        "/src/core/lib/foo.h:42: warning: parameters not documented"
    )
    assert m is not None
    assert m["file"] == "/src/core/lib/foo.h"
    assert m["line"] == "42"
    assert m["message"] == "parameters not documented"


def test_matches_error_lines_too():
    m = WARNING_RE.match("src/x.cpp:7: error: oh no")
    assert m is not None
    assert m["message"] == "oh no"


def test_handles_windows_style_path():
    # drive letter contains a colon - the lazy regex must still pick the
    # *line-number* colon, not the drive-letter one.
    m = WARNING_RE.match(r"C:\repo\src\x.cpp:11: warning: missing param")
    assert m is not None
    assert m["line"] == "11"
    assert m["file"] == r"C:\repo\src\x.cpp"


@pytest.mark.parametrize("noise", [
    "",
    "warning: doxygen-level message with no file",
    "    additional context line for the previous warning",
    "------------ banner ------------",
    "Generating HTML output...",
])
def test_skips_non_standard_lines(noise):
    assert WARNING_RE.match(noise) is None


# ---------- end-to-end ----------

def test_parse_warnings_filters_and_extracts(tmp_path: Path):
    log = tmp_path / "warnings.log"
    log.write_text(
        "/a/b/c.h:10: warning: missing doc\n"
        "this line is noise and should be ignored\n"
        "\n"
        "/a/b/c.h:20: warning: another one  \n"  # trailing whitespace
        "Generating HTML output\n"
    )
    rows = list(parse_warnings(log))
    assert rows == [
        ("10", "/a/b/c.h", "missing doc"),
        ("20", "/a/b/c.h", "another one"),
    ]


def test_write_csv_emits_header_and_rows(tmp_path: Path):
    out = tmp_path / "warnings.csv"
    n = write_csv(
        [("10", "a.h", "x"), ("20", "b.h", "y, with comma")],
        out,
    )
    assert n == 2
    lines = out.read_text(encoding="utf-8").splitlines()
    assert lines[0] == "Line,File,Message"
    assert lines[1] == "10,a.h,x"
    # csv writer must quote the value that contains a comma
    assert lines[2] == '20,b.h,"y, with comma"'

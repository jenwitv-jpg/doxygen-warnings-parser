from parser import WARNING_RE, parse_log, write_csv


def test_match_warning_line():
    m = WARNING_RE.match('/src/foo.h:42: warning: missing param')
    assert m is not None
    assert m.group(1) == '/src/foo.h'
    assert m.group(2) == '42'
    assert m.group(3) == 'missing param'


def test_match_error_line():
    m = WARNING_RE.match('src/x.cpp:7: error: oh no')
    assert m is not None
    assert m.group(3) == 'oh no'


def test_skip_empty_line():
    assert WARNING_RE.match('') is None


def test_skip_general_message():
    # doxygen sometimes prints messages without a file path
    assert WARNING_RE.match('warning: something general') is None


def test_skip_banner():
    assert WARNING_RE.match('--- some banner ---') is None


def test_parse_log_file(tmp_path):
    log = tmp_path / 'warnings.log'
    log.write_text(
        '/a/b.h:10: warning: missing doc\n'
        'this is noise\n'
        '/a/b.h:20: warning: another\n'
    )
    rows = parse_log(str(log))
    assert rows == [
        ['10', '/a/b.h', 'missing doc'],
        ['20', '/a/b.h', 'another'],
    ]


def test_write_csv_file(tmp_path):
    out = tmp_path / 'out.csv'
    rows = [['10', 'a.h', 'missing'], ['20', 'b.h', 'invalid']]
    write_csv(rows, str(out))
    text = out.read_text()
    assert 'Line,File,Message' in text
    assert '10,a.h,missing' in text
    assert '20,b.h,invalid' in text

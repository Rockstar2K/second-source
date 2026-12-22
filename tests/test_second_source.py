import os
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
pytest_plugins = ["pytester"]
CARD = 'claim = "c"\nsource = "{source}"\nconfirmed_by = "{who}"\ncheck = "checks:{check}"\n'


@pytest.mark.parametrize("source,who,check,outcome,text", [
    ("a table", "Ana", "good", "passed", None),
    ("a table", "", "good", "passed", "*unconfirmed cards*"),
    ("a table", "Ana", "bad", "failed", "*1 problem(s)*"),
    ("", "Ana", "good", "failed", "*card has no source*"),
])
def test_card(pytester, monkeypatch, source, who, check, outcome, text):
    pytester.makepyfile(checks="def good(): return []\ndef bad(): return ['x']\n")
    monkeypatch.setenv("PYTHONPATH", os.pathsep.join([str(ROOT), str(pytester.path)]))
    (pytester.path / "one.card.toml").write_text(CARD.format(source=source, who=who, check=check))
    result = pytester.runpytest_subprocess("-p", "second_source")
    result.assert_outcomes(**{outcome: 1})
    if text:
        result.stdout.fnmatch_lines([text])
    else:
        result.stdout.no_fnmatch_line("*unconfirmed*")

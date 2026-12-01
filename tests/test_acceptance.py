"""Run toy_robot.py the way a user would, on every file in test_data/.

Each NAME.txt is fed to the program and its output is compared with NAME.expected.
I add a new test case just by dropping in a new .txt / .expected pair.
"""

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
TEST_DATA = ROOT / "test_data"
CASES = sorted(TEST_DATA.glob("*.txt"))


@pytest.mark.parametrize("commands", CASES, ids=[case.stem for case in CASES])
def test_output_matches_expected(commands: Path) -> None:
    expected = commands.with_suffix(".expected").read_text(encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "toy_robot.py", str(commands)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0
    assert result.stdout == expected


def test_piped_input_gives_same_output() -> None:
    commands = TEST_DATA / "example_c.txt"
    result = subprocess.run(
        [sys.executable, "toy_robot.py"],
        cwd=ROOT,
        input=commands.read_text(encoding="utf-8"),
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.stdout == "3,3,NORTH\n"


def test_missing_file_exits_with_1() -> None:
    result = subprocess.run(
        [sys.executable, "toy_robot.py", "no_such_file.txt"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 1
    assert result.stdout == ""

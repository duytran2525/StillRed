"""Exercise the actual pytest JUnit writer, including a conflicting duplicate."""

import os
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from stillred.files import load
from stillred.history import InvalidHistory

SUITE = """from pathlib import Path
import os
import pytest


def test_delivery():
    if os.environ.get("OFFLINE") == "yes":
        pytest.skip("carrier offline")
    ready = Path("ready")
    if not ready.exists():
        ready.touch()
        pytest.fail("first attempt")
"""


class PytestReports(unittest.TestCase):
    def test_subtests_must_have_consistent_suite_totals(self):
        # Some pytest versions include subtests in the suite count while
        # serializing a single parent testcase. Never guess at missing cases.
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "pytest.ini").write_text("[pytest]\n", encoding="utf8")
            reports = root / "reports"
            (root / "test_groups.py").write_text(
                "import unittest\n\n"
                "class Checks(unittest.TestCase):\n"
                "    def test_sizes(self):\n"
                "        for size in (1, 2):\n"
                "            with self.subTest(size=size):\n"
                "                self.assertGreater(size, 0)\n",
                encoding="utf8",
            )
            result = subprocess.run(
                [sys.executable, "-B", "-m", "pytest", "-q", "--junitxml=reports/1.xml"],
                cwd=root,
                env=dict(os.environ, PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", PYTEST_ADDOPTS=""),
                capture_output=True,
                timeout=60,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            suite = ET.parse(reports / "1.xml").find("testsuite")
            self.assertIsNotNone(suite)
            cases = suite.findall("testcase")
            self.assertTrue(cases)
            if int(suite.attrib["tests"]) != len(cases):
                with self.assertRaisesRegex(InvalidHistory, "Suite tests count disagrees"):
                    load(reports)
            else:
                self.assertEqual(load(reports).unresolved, [])

    def test_failure_skip_duplicate_and_pass(self):
        for family in ("xunit1", "xunit2"):
            with self.subTest(junit_family=family):
                self._check_failure_skip_duplicate_and_pass(family)

    def _check_failure_skip_duplicate_and_pass(self, family):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "pytest.ini").write_text("[pytest]\n", encoding="utf8")
            reports = root / "reports"
            reports.mkdir()
            (root / "test_delivery.py").write_text(SUITE, encoding="utf-8")
            for number, expected in enumerate(["failed", "skipped", "ambiguous", "verified"], 1):
                if number == 3:
                    (root / "ready").unlink()
                files = ["test_delivery.py"] * (2 if number == 3 else 1)
                env = dict(
                    os.environ,
                    PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
                    PYTEST_ADDOPTS="",
                    OFFLINE="yes" if number == 2 else "no",
                )
                run = subprocess.run(
                    [
                        sys.executable,
                        "-B",
                        "-m",
                        "pytest",
                        "-q",
                        "--tb=no",
                        "--keep-duplicates",
                        "-o",
                        f"junit_family={family}",
                        f"--junitxml=reports/{number}.xml",
                        *files,
                    ],
                    env=env,
                    cwd=root,
                    capture_output=True,
                    timeout=60,
                )
                self.assertEqual(run.returncode, int(number in (1, 3)), run.stdout + run.stderr)
                history = load(reports)
                self.assertEqual(len(history.unresolved) + len(history.verified), 1)
                row = (history.unresolved or history.verified)[0]
                self.assertEqual(row["state"], expected)
                self.assertEqual(row["verified_by"], "4.xml" if number == 4 else None)

"""Rebuild cases.js with Python 3.11+ and the StillRed v0.3.0 release.

Run python -I generate.py /path/to/stillred.pyz in the gh-pages branch.
The first case uses the two untouched reports from examples/green.py.
Every other case adds one synthetic report in the same lane. Only the
selected subset of the six absent tests is present, and all of them pass.
"""

import contextlib
import hashlib
import io
import json
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
RELEASE = "a718945b7c36c2016c94ac956e64ed7bc185fb3d74d157bf22760744d237a115"
FILES = {
    "1-primary.xml": "b6aaa3cb444ef80a8cc880b6f4b50f8ee4b1ab34a2350a66e76564f9ad0bc8be",
    "2-primary.xml": "039d189e414322895aaa1072667d23860d99d94e3b922ebf585d6662e9c186e9",
}


def run(main, directory, option):
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        status = main(["check", str(directory), "--" + option])
    return status, output.getvalue()


def example(main, directory):
    status, raw = run(main, directory, "json")
    other, markdown = run(main, directory, "markdown")
    doc = json.loads(raw)
    if status != other or status != int(doc["unresolved_count"] > 0):
        raise RuntimeError("Unexpected check status")
    return {"exit": status, "json": doc, "markdown": markdown}


def generate(app, directory):
    if hashlib.sha256(app.read_bytes()).hexdigest() != RELEASE:
        raise ValueError("Use the original StillRed 0.3.0 portable app")
    sys.path.insert(0, str(app))
    from stillred.__main__ import main

    with zipfile.ZipFile(HERE / "reports.zip") as archive:
        for name, digest in FILES.items():
            data = archive.read("reports/" + name)
            if hashlib.sha256(data).hexdigest() != digest:
                raise ValueError("Unexpected example report")
            (directory / name).write_bytes(data)

    original = example(main, directory)
    missing = original["json"]["unresolved"]
    if len(missing) != 6 or original["json"]["verified_count"] != 4:
        raise ValueError("Unexpected findings")
    yield original

    for mask in range(1, 1 << len(missing)):
        count = mask.bit_count()
        suite = ET.Element(
            "testsuite", name="contract", tests=str(count), failures="0", errors="0", skipped="0"
        )
        for index, item in enumerate(missing):
            if mask & (1 << index):
                ET.SubElement(suite, "testcase", classname=item["classname"], name=item["name"])
        ET.ElementTree(suite).write(directory / "3-primary.xml", encoding="utf-8", xml_declaration=True)
        result = example(main, directory)
        if result["json"]["verified_count"] != 4 + count:
            raise RuntimeError("Unexpected simulation result")
        yield result


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        cases = list(generate(Path(sys.argv[1]).resolve(), Path(tmp)))
    payload = json.dumps(cases, separators=(",", ":"), ensure_ascii=True)
    (HERE / "cases.js").write_bytes(("const RUNS = " + payload + ";\n").encode("ascii"))

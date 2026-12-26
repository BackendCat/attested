"""Runs the example of README.md as it stands there, and compares what it shows.

    python3 tests/readme.py PROGRAM

Needs gh and a network. Also: the version is the same everywhere, and README.md names only options that the program has.
"""
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

program = Path(sys.argv[1]).resolve()
top = Path(__file__).resolve().parents[1]
readme = (top / "README.md").read_text()
version = re.search(r'^    version = "(.*)",$', (top / "MODULE.bazel").read_text(), re.M)[1]
says = subprocess.run([program, "--version"], capture_output=True, text=True).stdout
assert says == f"attested {version}\n", (says, version)
assert f"attested-{version}-linux-x86_64.tar.gz" in readme and f"## {version}" in (top / "CHANGELOG.md").read_text()

options = subprocess.run([program, "--help"], capture_output=True, text=True).stdout
calls = " ".join(re.findall(r"^attested verify .*(?:\\\n.*)*", readme, re.M)) + " ".join(re.findall(r"^\| `(--.*?)`", readme, re.M))
named = set(re.findall(r"--[a-z-]+", calls))
assert len(named) >= 6 and all(o in options for o in named), named

example = readme.split("## Example", 1)[1].split("\n## ", 1)[0]
fetch, check, shown, curl = re.findall(r"```(?:sh)?\n(.*?)```", example, re.S)
with tempfile.TemporaryDirectory() as folder:
    (Path(folder) / "attested").symlink_to(program)
    around = os.environ | {"PATH": folder + ":" + os.environ["PATH"]}
    subprocess.run(["bash", "-euc", fetch], cwd=folder, env=around, check=True, stdout=subprocess.DEVNULL)
    done = subprocess.run(["bash", "-euc", check], cwd=folder, env=around, check=True, capture_output=True, text=True)
    assert done.stdout == shown and not done.stderr, done
    other = check.replace("sha256:*.jsonl", "record.json").replace("trusted_root.jsonl", "trusted_root.json")
    # Without a login GitHub answers an address 60 times an hour, and the computers of its workflows share theirs.
    login = '-H "Authorization: Bearer $GH_TOKEN" ' if os.environ.get("GH_TOKEN") else ""
    curl = curl.replace("curl -fo record.json", f"curl {login}-fo record.json").replace("curl ", "curl -sS ")
    subprocess.run(["bash", "-euc", curl], cwd=folder, check=True)
    done = subprocess.run(["bash", "-euc", other], cwd=folder, env=around, check=True, capture_output=True, text=True)
    assert done.stdout == shown and not done.stderr, done
print("README.md shows what the program does")

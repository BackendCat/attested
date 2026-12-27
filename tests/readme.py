"""Runs the example of README.md as it stands there, and compares what it shows.

    python3 tests/readme.py PROGRAM

Needs gh and a network. Also: the version is the same everywhere, and README.md names only options that the program has.
"""
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

program = Path(sys.argv[1]).resolve()
top = Path(__file__).resolve().parents[1]
readme = (top / "README.md").read_text()
version = re.search(r'^ *version *= *"([^"]+)"', (top / "MODULE.bazel").read_text(), re.M)[1]
says = subprocess.run([program, "--version"], capture_output=True, text=True).stdout
assert says == f"attested {version}\n", (says, version)
assert f"attested-{version}-linux-x86_64.tar.gz" in readme and f"## {version}" in (top / "CHANGELOG.md").read_text()

options = subprocess.run([program, "--help"], capture_output=True, text=True).stdout
calls = re.findall(r"^ *attested verify .*", readme.replace("\\\n", " "), re.M)
calls += re.findall(r"^\| *`(--.*?)`", readme, re.M)
named = set(re.findall(r"--[a-z-]+", " ".join(calls)))
assert named and named <= set(re.findall(r"--[a-z-]+", options)), named

example = readme.split("## Example", 1)[1].split("\n## ", 1)[0]
ask, shown = re.findall(r"```(?:sh)?\n(.*?)```", example, re.S)
install = readme.split("## Install", 1)[1].split("\n## ", 1)[0]
blocks = re.findall(r"```(?:sh|text)?\n(.*?)```", install, re.S)
started, = (b for b in blocks if b.startswith("attested "))
offline, = (b for b in blocks if b.startswith("(cd examples"))
by_curl, = (b for b in blocks if "curl " in b and "./attested verify " in b)
by_gh, = (b for b in blocks if b.startswith("gh attestation download "))
assert started == says and " ".join(ask.split()) in " ".join(by_curl.split()), "Install makes another call than the example shows"
with tempfile.TemporaryDirectory() as folder:
    (Path(folder) / "attested").symlink_to(program)
    shutil.copytree(top / "examples", Path(folder) / "examples")
    done = subprocess.run(["bash", "-euc", offline], cwd=folder, check=True, capture_output=True, text=True)
    assert done.stdout == shown and not done.stderr, done

with tempfile.TemporaryDirectory() as folder:
    (Path(folder) / "attested").symlink_to(program)
    around = os.environ | {"PATH": folder + ":" + os.environ["PATH"]}
    # Without a login GitHub answers an address 60 times an hour, and the computers of its workflows share theirs.
    login = '-H "Authorization: Bearer $GH_TOKEN" ' if os.environ.get("GH_TOKEN") else ""
    curl = by_curl.replace("curl -fo record.json", f"curl {login}-fo record.json").replace("curl ", "curl -sS ")
    done = subprocess.run(["bash", "-euc", curl], cwd=folder, env=around, check=True, capture_output=True, text=True)
    assert done.stdout == shown and not done.stderr, done
    subprocess.run(["bash", "-euc", by_gh], cwd=folder, env=around, check=True, stdout=subprocess.DEVNULL)
    other = ask.replace("record.json", "sha256:*.jsonl").replace("trusted_root.json", "trusted_root.jsonl")
    done = subprocess.run(["bash", "-euc", other], cwd=folder, env=around, check=True, capture_output=True, text=True)
    assert done.stdout == shown and not done.stderr, done
print("README.md shows what the program does")

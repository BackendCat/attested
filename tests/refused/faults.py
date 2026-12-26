"""Plant one fault at a time. The build with proofs has to refuse each, at the contract that it breaks.

    python3 tests/refused/faults.py [WORD]     only the faults with WORD in their name

BUILD is the command that builds a label. A package is copied to tests/refused/work, and is built there without a fault first.
"""
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

TOP = Path(__file__).resolve().parents[2]
WORK = TOP / "tests/refused/work"
BUILD = os.environ.get("BUILD", "bazel build --noshow_progress").split()

# Name, package, file, what stands there, what is planted, and what the refusal has to name.
FAULTS = [
    # Which files, which bytes, which words of the call.
    ("only the first block is hashed", "cli", "main.rt",
     "        if count == 0 {\n            return Some(hashing::finish(&parts));",
     "        if count < BLOCK {\n            return Some(hashing::finish(&parts));", "hash_to_end"),
    ("half a verdict is enough", "cli", "main.rt",
     "Ok(count) if count == line.len() => Ok(0)", "Ok(count) if count <= line.len() => Ok(0)", "judge"),
    ("--tag means any", "cli", "main.rt", "    Wanted::Exactly(whole)\n", "    Wanted::Any\n", "tag"),
    ("--commit takes its own name as the value", "cli", "main.rt",
     "commit = Some(value.to_vec());", "commit = Some(flag.to_vec());", "flags"),
    ("--repo-id counts as the commit", "cli", "main.rt",
     "repository_id = Some(value.to_vec());", "commit = Some(value.to_vec());", "flags"),
    ("another root file without --root", "cli", "main.rt",
     'b"/etc/attested/trusted_root.jsonl"', 'b"/tmp/attested/trusted_root.jsonl"', "flags"),
    # The question.
    ("--repo-id is not compared", "review", "lib.rt",
     'require("--repo-id", &policy.repository_id, &ask.repository_id)',
     'require("--repo-id", &policy.repository_id, &policy.repository_id)', "compare"),
    ("any covers pull requests", "review", "lib.rt", "if is_pull(actual) {", "if is_pull(actual) && actual.len() > 99 {", "agree"),
    ("a branch counts as a tag", "review", "lib.rt",
     'name.len() >= 10 && x509::der::is(name, 0, 10, b"refs/tags/")', "name.len() >= 10", "is_tag"),
    ("another tree of the log", "review", "lib.rt",
     "rekor.sigstore.dev - 4550998590437189948", "rekor.sigstore.dev - 4550998590437189949", "pinned"),
    ("half a line of the root file", "review", "lib.rt",
     "    'bytes: for &b in text {\n        if b == 10 {", "    'bytes: for &b in text {\n        if b == 10 || b == 125 {", "public_root"),
    ("the verdict says asked and it was not", "review", "lib.rt",
     'policy.workflow.is_some(), b"--workflow "', 'true, b"--workflow "', "verdict"),
    ("the verdict is silent about a branch", "review", "lib.rt", "&note(tag)", "&note(true)", "verdict"),
    ("a date that nobody read again", "review", "date.rt", "if read == seconds * 1000 {", "if read >= seconds {", "date"),
    # The evidence.
    ("the certificate log is not asked", "parts/attested", "lib.rt",
     "    if !promise::promised(b, &issuer, &ct.key, ct.start, ct.end) {",
     "    if !promise::promised(b, &issuer, &ct.key, ct.start, ct.end) && b.is_empty() {", "certified"),
    ("the log may hold another statement", "parts/attested", "lib.rt",
     "    if body != i.body.as_slice() {", "    if body.len() != i.body.len() {", "logged"),
    ("the time is not signed", "parts/attested", "lib.rt",
     "&log.key, log.start, log.end, &i.promise) {", "&log.key, log.start, log.end, &i.promise) && i.promise.is_empty() {", "logged"),
    ("a certificate counts five minutes longer", "parts/issuance", "lib.rt",
     "time > c.not_after {", "time > c.not_after.saturating_add(300) {", "profile"),
    ("a leaf may sign certificates", "parts/issuance", "lib.rt",
     "bits >= 128 && (bits / 4) % 2 == 0", "bits >= 128", "purpose"),
    ("a second name in the certificate", "parts/identity", "lib.rt",
     "j == e && z == j && a < z && is(b, a, z, value)", "j == e && a < z && is(b, a, z, value)", "name"),
    ("the checkpoint without its size", "parts/rekor", "lib.rt",
     'join(&first, &decimal(size), b"\\n")', 'join(&first, &decimal(size / 2), b"\\n")', "checkpoint"),
    ("a hash of another length is passed over", "parts/merkle", "lib.rt",
     "        if item.len() != 32 {\n            return None;", "        if item.len() != 32 {\n            continue;", "fixed"),
    ("a digest with another name counts", "parts/statement", "lib.rt", 'd.get("sha256")', 'd.get("sha512")', "subject"),
    ("a field that stands twice", "parts/statement", "lib.rt",
     "if !fresh(key.as_bytes(), tail) || !unique(child) {", "if !unique(child) {", "unique"),
    ("an authority past its end", "parts/trusted", "lib.rt",
     "&& start == ca.start && end == ca.end", "&& start == ca.start && end <= ca.end", "authority"),
    ("the hash forgets how long the file is", "hashing", "lib.rt",
     "last_blocks(&parts.rest, parts.count)", "last_blocks(&parts.rest, parts.rest.len())", "finish"),
]
TARGET = {"cli": "attested_cli"}


def places(log):
    """The functions of whose contracts a proof failed: those that the message names, or the answer in proofs/ that it points at."""
    found = re.findall(r"^error: `(\S+)` has goals", log, re.M)
    for file, line in re.findall(r"--> (?:\S*/)?work/(proofs/\S+?):(\d+)", log):
        for text in reversed((WORK / file).read_text().splitlines()[:int(line)]):
            if text.startswith("pub "):
                found.append(text.split()[1])
                break
    return list(dict.fromkeys(found))


def build(package):
    target = TARGET.get(package, Path(package).name)
    module = os.environ.get("MODULE", "")
    p = subprocess.run([*BUILD, f"{module}//tests/refused/work:{target}"], cwd=TOP, capture_output=True, text=True)
    return p.returncode == 0, p.stdout + p.stderr


def copy(package):
    shutil.rmtree(WORK, ignore_errors=True)
    shutil.copytree(TOP / package, WORK)


def main():
    word = sys.argv[1] if len(sys.argv) > 1 else ""
    chosen = [f for f in FAULTS if word in f[0]]
    wrong = 0
    try:
        for package in dict.fromkeys(f[1] for f in chosen):
            copy(package)
            good, log = build(package)
            if not good:
                raise SystemExit(f"{log}\n{package} doesn't build without a fault")
            for name, where, file, old, new, function in chosen:
                if where != package:
                    continue
                copy(package)
                path = WORK / "src" / file
                text = path.read_text()
                assert text.count(old) == 1, (name, text.count(old))
                path.write_text(text.replace(old, new))
                good, log = build(package)
                failed = places(log)
                refused = not good and any(function in f for f in failed)
                wrong += not refused
                print("refused" if refused else "ACCEPTED" if good else "REFUSED ELSEWHERE", "|", name, "|", *failed, flush=True)
                if not refused and not good:
                    print(log)
    finally:
        shutil.rmtree(WORK, ignore_errors=True)
    print(f"{len(chosen)} faults, {wrong} not refused where they should be")
    sys.exit(bool(wrong))


if __name__ == "__main__":
    main()

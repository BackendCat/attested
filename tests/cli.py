"""Limits, wrong calls and damaged files, against one real release.

    gh release download v0.2.1 -R BackendCat/turnabout -p turnabout
    gh attestation download turnabout -R BackendCat/turnabout
    gh attestation trusted-root > trusted_root.jsonl
    python3 tests/cli.py BINARY turnabout sha256:*.jsonl trusted_root.jsonl

It reads turnabout and never runs it.
"""
import base64
import hashlib
import json
import os
import re
from pathlib import Path
import subprocess
import sys
import tempfile

BINARY, FILE, BUNDLES, ROOT = sys.argv[1:]
REPO = "BackendCat/turnabout"
WORKFLOW = ".github/workflows/release.yml"
COMMIT = "0b47561d7def77b03f946543caca8f191e0d8950"
TAG = ("--tag", "v0.2.1")
MIB = 1 << 20
tmp = tempfile.TemporaryDirectory()
file, bundle, root = (Path(tmp.name) / n for n in ("file", "bundle", "root"))
count = 0


def call(*args, sink=subprocess.PIPE):
    global count
    count += 1
    return subprocess.run([BINARY, *args], stdout=sink, stderr=subprocess.PIPE, timeout=60)


def check(status, *asked, reason="", path=file, repo=REPO, proof=bundle, keys=root, sink=subprocess.PIPE, warns=False):
    p = call("verify", path, "--bundle", proof, "--repo", repo, "--root", keys, *asked, sink=sink)
    says = p.stderr.decode()
    assert p.returncode == status and reason in says, (asked, status, reason, p)
    begin = {0: "attested: " if warns else "", 1: "attested: REFUSED: ", 2: "attested: no verdict: ", 3: "attested: "}[status]
    assert (says.startswith(begin) if begin else not says), p
    assert bool(p.stdout) == (status == 0) or sink != subprocess.PIPE, p
    return p.stdout


def wrong(reason, *words):
    """A call that is no question: status 3, a reason of its own, and no verdict."""
    p = call(*words)
    assert p.returncode == 3 and not p.stdout and reason in p.stderr.decode(), (words, reason, p)


def edited(path, text, change):
    value = json.loads(text)
    change(value)
    path.write_text(json.dumps(value) + "\n")


def entry(value):
    return value["verificationMaterial"]["tlogEntries"][0]


data = Path(FILE).read_bytes()
first, second = Path(BUNDLES).read_bytes().splitlines(keepends=True)
if b"refs/tags/v0.2.1" not in base64.b64decode(json.loads(first)["dsseEnvelope"]["payload"]):
    first, second = second, first
two_roots = Path(ROOT).read_bytes()
public = next(l for l in two_roots.splitlines(keepends=True) if b"https://rekor.sigstore.dev" in l)
file.write_bytes(data)
bundle.write_bytes(first)
root.write_bytes(two_roots)

# The verdict, and one wrong value in each place.
verdict = check(0, *TAG, "--commit", COMMIT, "--repo-id", "1510269663", "--workflow", "release.yml").decode()
for text in (hashlib.sha256(data).hexdigest(), f"asked      --repo {REPO}", "asked      --ref refs/tags/v0.2.1",
             f"asked      --workflow {WORKFLOW}", f"asked      --commit {COMMIT}", "asked      --repo-id 1510269663",
             "trigger: push", "runner: github-hosted", f"started by: https://github.com/{REPO}",
             "name of the file: turnabout", "signed at: 2026-12-26T0", "not whether the file is harmless"):
    assert text in verdict, (text, verdict)
partial = check(0, "--ref", "refs/tags/v0.2.1").decode()
assert "not asked" not in verdict
assert set(re.findall(r"not asked +(--[a-z-]+)", partial)) == {"--commit", "--repo-id", "--workflow"}
assert check(0, *TAG, "--workflow", WORKFLOW) == check(0, *TAG, "--workflow", "release.yml")
check(1, "--tag", "v0.2.0", reason="another version")
check(1, "--tag", "0.2.1", reason="another version")
check(1, "--ref", "refs/heads/main", reason="refs/tags/v0.2.1")
check(1, *TAG, "--commit", "a" * 40, reason=COMMIT)
check(1, *TAG, "--workflow", "other.yml", reason=WORKFLOW)
check(1, *TAG, "--repo-id", "42", reason="1510269663")
check(1, *TAG, repo="BackendCat/vintage", reason="another project or a fork")
check(1, *TAG, repo=REPO.lower(), reason="Capital letters count")

# Wrong calls. Each has its own reason.
rest = ("--bundle", bundle, "--repo", REPO)
wrong("use it as: attested verify FILE")
wrong("use it as", "verify")
wrong("the first word is verify", "check", file, *rest, *TAG)
wrong("FILE comes first", "verify", "--bundle", bundle, file)
wrong("which project?", "verify", file, "--bundle", bundle, *TAG)
wrong("which version?", "verify", file, *rest)
wrong("gh attestation download FILE --repo " + REPO, "verify", file, "--repo", REPO, *TAG)
wrong("If a * stands for several files", "verify", file, *rest, *TAG, "another-file", "x")
wrong("there is no option --oops", "verify", file, *rest, "--oops", "a")
wrong("--tag takes the tag alone", "verify", file, *rest, "--tag", "refs/tags/v0.2.1")
wrong("One of --tag and --ref is enough", "verify", file, *rest, *TAG, "--ref", "refs/heads/main")
wrong("the word any", "verify", file, *rest, "--ref", "main")
wrong("OWNER/NAME, once", "verify", file, *rest, *TAG, "--repo", REPO)
wrong("--repo takes OWNER/NAME", "verify", file, "--bundle", bundle, "--repo", "https://github.com/" + REPO, *TAG)
wrong("all 40 digits", "verify", file, *rest, *TAG, "--commit", COMMIT[:7])
wrong("all 40 digits", "verify", file, *rest, *TAG, "--commit", COMMIT.upper())
wrong("--workflow takes a file name", "verify", file, *rest, *TAG, "--workflow", "Release")
wrong("--repo-id takes a number", "verify", file, *rest, *TAG, "--repo-id", "1x")
wrong("--tag takes", "verify", file, *rest, "--tag")
wrong("--tag takes", "verify", file, *rest, "--tag", "--commit", COMMIT)
wrong("--tag takes", "verify", file, *rest, "--tag", "v1\nasked --tag v2")
for word, begin in ("--help", b"attested 0.2.2\n\nattested verify FILE"), ("--version", b"attested 0.2.2\n"):
    p = call(word)
    assert p.returncode == 0 and p.stdout.startswith(begin) and not p.stderr, p
wrong("the first word is verify", "--help", "me", "now")

# Paths, files that can't be read, output that can't be written.
check(2, *TAG, path="x" * 4095)
check(3, *TAG, path="x" * 4096)
for place in "proof", "keys":
    check(2, *TAG, **{place: "x" * 4095})
    check(3, *TAG, **{place: "x" * 4096})
check(2, *TAG, path=Path(tmp.name) / "missing")
check(2, *TAG, path=tmp.name)
with open("/dev/full", "wb") as full:
    check(2, *TAG, sink=full)
read, write = os.pipe()
os.close(read)
check(2, *TAG, sink=write)
os.close(write)
for target, content in (root, two_roots), (bundle, first):
    target.unlink()
    check(2, *TAG)
    target.write_bytes(content.ljust(MIB, b" "))
    check(0, *TAG)
    target.write_bytes(content.ljust(MIB + 1, b" "))
    check(2, *TAG, reason="over 1 MiB")
    target.write_bytes(content)

# The root file.
root.write_bytes(public)
check(0, *TAG)
root.write_bytes(b"".join(reversed(two_roots.splitlines(keepends=True))))
check(0, *TAG)
root.write_bytes(next(l for l in two_roots.splitlines(keepends=True) if l != public))
check(1, *TAG, reason="Sigstore's public instance")
root.write_bytes(b"")
check(1, *TAG, reason="gh attestation trusted-root")
for key in "certificateAuthorities", "ctlogs", "tlogs":
    edited(root, public, lambda v: v.update({key: (v[key] * 8)[:8]}))
    check(0, *TAG)
    edited(root, public, lambda v: v.update({key: (v[key] * 9)[:9]}))
    check(1, *TAG, reason="over 8 entries")
root.write_bytes(two_roots)
os.utime(root, (1798243200 - 89 * 86400,) * 2)
check(0, *TAG)
os.utime(root, (1798243200 - 200 * 86400,) * 2)
check(0, *TAG, warns=True)
os.utime(root)

# Several records, and records that can't be read.
for pair in first + second, second + first:
    bundle.write_bytes(pair)
    check(0, *TAG)
    check(1, "--ref", "refs/heads/other", reason="record 2")
bundle.write_bytes(first * 30)
check(0, *TAG)
bundle.write_bytes(first * 31)
check(1, *TAG, reason="over 30 records")
bundle.write_bytes(b'{"unknown":0}\n' + first)
check(0, *TAG)
for bad in b"", b"null", b"{", b"{}", first + b"{", first[:-9], b'{"bad":1,"bad":2}', b"\xff", b'{"' + b"x" * 60000 + b'":1}', \
        b'{"attestations":[' + first + b"]}", b'{"attestations":[]}', b'{"attestations":[{"bundle":null,"bundle_url":"https://x"}]}':
    bundle.write_bytes(bad)
    check(1, *TAG)
bundle.write_bytes(b'{"message":"Not Found","status":"404"}')
check(1, *TAG, reason="GitHub's answer 'Not Found'")
for records, status in ([second, first], 0), ([second], 1), ([first] * 30, 0), ([first] * 31, 1):
    answer = {"attestations": [{"bundle": json.loads(r), "bundle_url": "https://x", "repository_id": 1} for r in records]}
    bundle.write_text(json.dumps(answer, indent=2))
    check(status, *TAG)
for field in "canonicalizedBody", "integratedTime", "logIndex", "inclusionPromise", "inclusionProof", "logId":
    edited(bundle, first, lambda v: entry(v).pop(field))
    check(1, *TAG)
for hashes in 64, 65:
    edited(bundle, first, lambda v: entry(v)["inclusionProof"].update(hashes=[base64.b64encode(bytes(32)).decode()] * hashes))
    check(1, *TAG)
edited(bundle, first, lambda v: entry(v)["inclusionProof"]["checkpoint"].update(envelope="rekor.sigstore.dev - 99\n1\nAA==\n\n"))
check(1, *TAG, reason="newer version of attested")
edited(bundle, first, lambda v: v["dsseEnvelope"].update(payload=base64.b64encode(b"[" * 3000 + b"]" * 3000).decode()))
check(1, *TAG)
bundle.write_bytes(first)

# The file: one bit, and sizes about the block of the hash and of the reader.
for place in 0, len(data) // 2, len(data) - 1:
    changed = bytearray(data)
    changed[place] ^= 1
    file.write_bytes(changed)
    check(1, *TAG, reason="SHA-256 " + hashlib.sha256(changed).hexdigest())
for length in 0, 1, 55, 56, 63, 64, 65, 119, 120, 65535, 65536, 65537, 65536 * 3 + 7, 200 * MIB:
    with file.open("wb") as f:
        f.truncate(length)
    digest = hashlib.sha256(file.read_bytes()).hexdigest()
    check(1, *TAG, reason="SHA-256 " + digest)
tmp.cleanup()
print(count, "checks passed")

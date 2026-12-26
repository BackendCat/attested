"""Boundary tests. Arguments are the verifier, turnabout v0.2.1,
its two-line GitHub download and the public root. Never run turnabout.
"""
import base64
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


binary, artifact, bundles, trust = sys.argv[1:]
repo = "BackendCat/turnabout"
workflow = ".github/workflows/release.yml"
tag = "refs/tags/v0.2.1"
commit = "0b47561d7def77b03f946543caca8f191e0d8950"
count = 0
with tempfile.TemporaryDirectory() as directory:
    tmp = Path(directory)
    file, bundle, root = (tmp / n for n in ("file", "bundle", "root"))
    data = Path(artifact).read_bytes()
    lines = Path(bundles).read_bytes().splitlines(keepends=True)
    assert len(lines) == 2
    first, second = lines
    if tag.encode() not in base64.b64decode(json.loads(first)["dsseEnvelope"]["payload"]):
        first, second = second, first
    original = Path(trust).read_bytes()
    root.write_bytes(original)
    file.write_bytes(data)
    bundle.write_bytes(first)

    def check(status, *extra, path=file, repository=repo, proof=bundle, keys=root, reason="", sink=subprocess.PIPE):
        global count
        cmd = [binary, "verify", path, "--bundle", proof, "--repo", repository, "--root", keys, *extra]
        p = subprocess.run(cmd, stdout=sink, stderr=subprocess.PIPE, timeout=40)
        assert p.returncode == status, (status, p.returncode, p.stderr[:400], str(cmd)[:300])
        assert reason.encode() in p.stderr, (reason, p.stderr[:400])
        if status:
            assert not p.stdout and p.stderr.startswith(b"attested: "), p
        else:
            assert not p.stderr and p.stdout.endswith(b"\n")
        count += 1
        return p.stdout

    verdict = check(0, "--ref", tag, "--commit", commit, "--repo-id", "1510269663", "--workflow", workflow)
    for text in [hashlib.sha256(data).hexdigest(), repo, workflow, commit, tag, "Trigger: push", "Runner: github-hosted",
                 "Subject name: turnabout", "Starting workflow: https://github.com/" + repo,
                 "Log time (Unix seconds UTC): 1798247807", "does not establish"]:
        assert text.encode() in verdict
    check(1, "--commit", "a" * 40, reason=commit)
    check(1, "--ref", "refs/tags/wrong", reason=tag)
    check(1, "--workflow", workflow + "x", reason=workflow)
    check(1, "--repo-id", "42", reason="1510269663")
    check(1, repository="BackendCat/another", reason=repo)
    for flag, prefix in [("--workflow", ".github/workflows/"), ("--ref", "refs/"), ("--repo-id", "")]:
        limit = prefix.ljust(1024, "1")
        check(1, flag, limit)
        check(3, flag, limit + "1")
    check(1, repository="a/" + "b" * 1022)
    check(3, repository="a/" + "b" * 1023)
    for bad in [("--commit", "a" * 39), ("--commit", "a" * 41), ("--repo", repo),
                ("--ref", "refs/"), ("--workflow", ".github/workflows/"),
                ("--ref", "main"), ("--workflow", "release.yml"), ("--repo-id", "1x"),
                ("--ref", "refs/heads/\n"), ("--oops", "a"), ("--ref",)]:
        check(3, *bad, reason="usage")
    check(2, path="x" * 4095)
    check(3, path="x" * 4096)
    for name in ["proof", "keys"]:
        check(2, **{name: "x" * 4095})
        check(3, **{name: "x" * 4096})
    check(2, path=tmp / "missing", reason="artifact")
    check(2, path=tmp, reason="artifact")
    with open("/dev/full", "wb") as full:
        check(2, sink=full, reason="write")
    read, write = os.pipe()
    os.close(read)
    try:
        check(2, sink=write, reason="write")
    finally:
        os.close(write)
    root.unlink()
    check(2, reason="root")
    for target, content in [(root, original), (bundle, first)]:
        target.unlink(missing_ok=True)
        check(2)
        target.write_bytes(content.ljust(1 << 20, b" "))
        check(0)
        target.write_bytes(content.ljust((1 << 20) + 1, b" "))
        check(2, reason="1048576")
        target.write_bytes(content)
    for key in ["certificateAuthorities", "ctlogs", "tlogs"]:
        obj = json.loads(original)
        obj[key] = (obj[key] * 8)[:8]
        root.write_text(json.dumps(obj))
        check(0)
        obj[key].append(obj[key][0])
        root.write_text(json.dumps(obj))
        check(1, reason="1 to 8")
    root.write_bytes(original)
    for fields, status in [(256, 0), (257, 1)]:
        obj = json.loads(original)
        obj.update(dict.fromkeys(map(str, range(fields - len(obj)))))
        root.write_text(json.dumps(obj))
        check(status, reason="256" if status else "")
    for depth, status in [(128, 0), (129, 1)]:
        obj = json.loads(original)
        obj["extra"] = json.loads("[" * (depth - 1) + "0" + "]" * (depth - 1))
        root.write_text(json.dumps(obj))
        check(status, reason="128" if status else "")
    root.write_bytes(original)
    for pair in [first + second, second + first]:
        bundle.write_bytes(pair)
        assert check(0, "--ref", tag) == verdict
        check(1, "--ref", "refs/heads/other", reason="bundle 2")
    bundle.write_bytes(first * 30)
    check(0)
    bundle.write_bytes(first * 31)
    check(1, reason="30")
    for bad in [b"", b"null", b"{", b"{}", first + b"{", b"{}\n" + first,
                b'{"bad":1,"bad":2}', b"\xff", b'{"' + b"x" * 60000 + b'":1}']:
        bundle.write_bytes(bad)
        check(1, reason="expected")
    bundle.write_bytes(first + b"{")
    check(1, reason="bundle line 2")
    bundle.write_bytes(first + b'{"unknown":0}\n')
    check(1, reason="bundle 2")
    for field, reason in [("canonicalizedBody", "log entry in base64"),
                          ("integratedTime", "Unix seconds"),
                          ("logIndex", "entry number"),
                          ("inclusionPromise", "time signature")]:
        obj = json.loads(first)
        del obj["verificationMaterial"]["tlogEntries"][0][field]
        bundle.write_text(json.dumps(obj))
        check(1, reason=reason)
    for n in (64, 65):
        obj = json.loads(first)
        proof = obj["verificationMaterial"]["tlogEntries"][0]["inclusionProof"]
        proof["hashes"] = [base64.b64encode(bytes(32)).decode()] * n
        bundle.write_text(json.dumps(obj))
        check(1, reason="path or checkpoint" if n == 64 else "64")
    for n in (256, 257):
        wide = json.dumps(dict.fromkeys(map(str, range(n)))).encode()
        bundle.write_bytes(wide)
        check(1, reason="unsupported field" if n == 256 else "256")
        obj = json.loads(first)
        obj["dsseEnvelope"]["payload"] = base64.b64encode(wide).decode()
        bundle.write_text(json.dumps(obj))
        check(1, reason="signature" if n == 256 else "256")
    bundle.write_bytes(first)
    file.write_bytes(data[:-1] + bytes([data[-1] ^ 1]))
    check(1, reason="SHA-256")
    for length in (0, 65535, 65536, 65537, 134217728, 134217729):
        with file.open("wb") as f:
            f.truncate(length)
        if length > 134217728:
            check(2, reason="134217728")
        else:
            check(1, reason="SHA-256")
print(count, "checks passed")

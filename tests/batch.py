"""Run the shipped helper against a local API stand-in and made.py's test build."""
from pathlib import Path
import os, shutil, subprocess, sys, tempfile
import made

with tempfile.TemporaryDirectory() as folder:
    d = Path(folder)
    helper = d / "attested-batch"
    shutil.copy(Path(__file__).resolve().parents[1] / helper.name, helper)
    (d / "attested").symlink_to(Path(sys.argv[1]).resolve())
    (d / "root").write_bytes(made.compact(made.trusted_root()))
    a, b = "one wheel", "two.whl"
    (d/a).write_bytes(made.FILE)
    (d/b).write_bytes(b"second")
    for path in a, b:
        data = (d/path).read_bytes()
        record = made.bundle(made.CASES[0] | {"statement": made.edit(
            lambda s: s.update(subject=[made.subject("other", b"x"), made.subject(path, data)]))})
        (d/made.sha(data).hex()).write_bytes(made.compact({"attestations": [{"bundle": record}]}))
    curl = d / "curl"
    curl.write_text("""#!/bin/bash
set -eu
echo called >> calls
[[ $1 == -qfsS && $4 == https://api.github.com/repos/made/tool/attestations/sha256:* ]] || exit 9
cat "${4##*:}"
""")
    curl.chmod(0o700)
    def run(code, *args):
        r = subprocess.run([helper, *args], cwd=d, env={"PATH": f"{d}:/usr/bin:/bin", "HOME": folder},
                           capture_output=True, timeout=20)
        assert r.returncode == code, (args, r.returncode, r.stderr)
        return r.stdout
    policy = ["verify", "made/tool", "root", "v1", "release.yml", "11"*20]
    run(3, *policy)
    run(2, *policy, a)
    run(0, "fetch", "made/tool", a, b)
    old = (d/(a+".attestation.json")).read_bytes()
    run(1, "fetch", "made/tool", a)
    assert (d/(a+".attestation.json")).read_bytes() == old
    (d/a).write_bytes(b"unavailable")
    run(1, "fetch", "made/tool", a)
    assert (d/(a+".attestation.json")).read_bytes() == old
    (d/a).write_bytes(made.FILE)
    assert run(0, *policy, a, b).count(b"GitHub Actions signed") == 2
    for i, wrong in [(1, "fork/tool"), (3, "v2"), (4, "nightly.yml"), (5, "22"*20)]:
        args = policy.copy()
        args[i] = wrong
        run(1, *args, a, b)
    (d/b).write_bytes(b"changed")
    run(1, *policy, a, b)
    run(1, *policy, b, a)
    assert (d/"calls").read_text().splitlines() == ["called"]*4
    print("12 batch checks passed, 4 mock API calls, none during verification")

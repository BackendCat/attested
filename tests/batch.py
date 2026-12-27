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
echo "$operation" >> calls
[[ $1 == -qfsS && $4 == https://api.github.com/repos/made/tool/attestations/sha256:* ]] || exit 9
cat "${4##*:}"
""")
    curl.chmod(0o700)
    def run(code, *args):
        r = subprocess.run([helper, *args], cwd=d, env={"PATH": f"{d}:/usr/bin:/bin", "HOME": folder,
                           "operation": "invalid" if code == 3 else args[0]},
                           stdin=subprocess.DEVNULL, capture_output=True, timeout=20)
        assert r.returncode == code, (args, r.returncode, r.stderr)
        if args[0] == "verify" and code in (0, 1):
            assert [x for x in r.stdout.splitlines() if x.startswith(b"Checking ")] == [
                x for x in r.stderr.splitlines() if x.startswith(b"Checking ")]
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
    assert not run(3, *policy, a, b, a)
    assert not run(3, *policy, a, "./" + a)
    assert not run(3, "fetch", "made/tool", a, a)
    os.link(d/a, d/"alias")
    assert not run(3, *policy, a, "alias")
    os.link(d/a, d/"-")
    run(0, "fetch", "made/tool", "-")
    assert (d/"-.attestation.json").read_bytes() == old
    assert run(0, *policy, "-").startswith(b"Checking -\n")
    assert not run(3, *policy, "-", "./-")
    assert not run(3, "fetch", "made/tool", "-", a)
    for path in ["one\nsecond", "one\rsecond", "--wheel"]:
        shutil.copy(d/a, d/path)
        if path == "--wheel":
            run(0, "fetch", "made/tool", path)
            assert (d/(path+".attestation.json")).read_bytes() == old
            assert run(0, *policy, path).startswith(b"Checking --wheel\n")
        else:
            assert not run(3, *policy, path)
            assert not run(3, "fetch", "made/tool", path)
    assert not run(2, *policy, a, "absent", b)
    labels = [b"Checking one\\ wheel\n", b"Checking two.whl\n"]
    first, second = run(0, *policy, a), run(0, *policy, b)
    for label, answer, name in zip(labels, (first, second), (a, b)):
        assert answer.startswith(label + b"GitHub Actions signed")
        assert made.sha((d/name).read_bytes()).hex().encode() in answer
    assert run(0, *policy, a, b) == first + second
    assert run(0, *policy, b, a) == second + first
    for i, wrong in [(1, "fork/tool"), (3, "v2"), (4, "nightly.yml"), (5, "22"*20)]:
        args = policy.copy()
        args[i] = wrong
        run(1, *args, a, b)
    (d/b).write_bytes(b"changed")
    run(1, *policy, a, b)
    run(1, *policy, b, a)
    stopped = run(1, *policy, a, b, "--wheel")
    assert stopped.startswith(first + labels[1]) and b"Checking --wheel" not in stopped, stopped
    assert set((d/"calls").read_text().splitlines()) == {"fetch"}
    print("batch checks passed, no API calls during verification")

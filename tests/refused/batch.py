"""Run after tests/batch.py with the same made-up verifier. Each change must fail an assertion."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

exe = Path(sys.argv[1]).resolve()
original = Path("attested-batch").read_text()
changes = [
    ('--workflow "$workflow"', '', 'run(1, *args'),
    ('--commit "$commit"', '', 'run(1, *args'),
    ('--tag "$tag"', '--ref any', 'run(1, *args'),
    ('--commit "$commit"', '--commit "$commit" || true', 'run(1, *args'),
    ('ln -T --', 'ln -fT --', 'run(1, "fetch"'),
    ('path=./-', 'path=-', 'run(3, *policy, "-", "./-")'),
    ('if [[ ${seen[$id]+yes} ]]', 'if false', 'run(3, *policy, a, b, a)'),
]
for old, new, witness in changes:
    with tempfile.TemporaryDirectory() as folder:
        d = Path(folder)
        (d / "tests").mkdir()
        for name in ("batch.py", "made.py"):
            shutil.copy(Path("tests") / name, d / "tests")
        helper = d / "attested-batch"
        assert original.count(old) == 1
        helper.write_text(original.replace(old, new))
        helper.chmod(0o755)
        run = subprocess.run([sys.executable, "-B", d / "tests/batch.py", exe],
                             capture_output=True, text=True, timeout=60)
        assert run.returncode == 1 and "AssertionError" in run.stderr and witness in run.stderr, (old, run.stderr)
        print("caught", old, "=>", new)

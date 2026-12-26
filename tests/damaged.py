"""Change one bit of a real record, and ask gh too.

    python3 tests/damaged.py BINARY FILE BUNDLE REPO ROOT [--every N]

Changes the lowest bit of every Nth byte of BUNDLE, one at a time. Stops at
the first record that gh refuses and the program takes. Both work offline.
"""
import argparse
import collections
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import tempfile


def judge(command):
    p = subprocess.run(command, capture_output=True, timeout=60)
    if p.returncode not in (0, 1):
        raise RuntimeError((command, p.returncode, p.stderr[:300]))
    return p.returncode, p.stderr.decode(errors="replace").strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for name in "binary", "file", "bundle", "repo", "root":
        parser.add_argument(name)
    parser.add_argument("--every", type=int, default=1)
    args = parser.parse_args()
    text = Path(args.bundle).read_bytes().splitlines(keepends=True)[0]
    totals = collections.Counter()
    reasons = collections.Counter()
    with tempfile.TemporaryDirectory() as tmp:
        def ask(place):
            changed = bytearray(text)
            if place is not None:
                changed[place] ^= 1
            bundle = Path(tmp) / f"{place}.jsonl"
            bundle.write_bytes(changed)
            common = [args.file, "--bundle", bundle, "--repo", args.repo]
            theirs = judge(["gh", "attestation", "verify", *common, "--custom-trusted-root", args.root])
            ours = judge([args.binary, "verify", *common, "--root", args.root, "--ref", "any"])
            bundle.unlink()
            return place, theirs, ours

        _, theirs, ours = ask(None)
        assert theirs[0] == ours[0] == 0, (theirs, ours)
        with ThreadPoolExecutor(4) as pool:
            for place, theirs, ours in pool.map(ask, range(0, len(text), args.every)):
                if theirs[0] and not ours[0]:
                    raise SystemExit(f"WRONG: only gh refuses a change at byte {place}: {theirs[1]}")
                totals[theirs[0], ours[0]] += 1
                if ours[0] and not theirs[0]:
                    reasons[ours[1]] += 1
    print(f"{sum(totals.values())} changed records: {totals[1, 1]} refused by both, "
          f"{totals[0, 0]} taken by both, {totals[0, 1]} taken by gh alone")
    for reason, times in reasons.most_common():
        print(f"  {times}  {reason[:160]}")


if __name__ == "__main__":
    main()

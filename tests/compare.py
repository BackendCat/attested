"""Compare local files offline. Stop at the first less strict answer."""
import argparse
import collections
from pathlib import Path
import subprocess
import tempfile


def judge(cmd):
    p = subprocess.run(cmd, capture_output=True, timeout=45)
    if p.returncode not in (0, 1):
        raise RuntimeError((cmd, p.returncode, p.stderr[:300]))
    return p.returncode, p.stderr.decode(errors="replace").strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary")
    parser.add_argument("file")
    parser.add_argument("bundle", type=Path)
    parser.add_argument("repo")
    parser.add_argument("root")
    parser.add_argument("--sweep", action="store_true")
    parser.add_argument("--gh-codes", type=Path, help="reuse one gh status per byte of this exact input")
    args = parser.parse_args()
    text = args.bundle.read_bytes()
    codes = None
    if args.gh_codes:
        codes = list(map(int, args.gh_codes.read_text().splitlines()))
        if not args.sweep or len(codes) != len(text) or set(codes) - {0, 1}:
            parser.error("invalid gh results for this sweep")
    totals = collections.Counter()
    reasons = collections.Counter()
    with tempfile.TemporaryDirectory() as tmp:
        bundle = Path(tmp) / "bundle.jsonl"
        common = [args.file, "--bundle", bundle, "--repo", args.repo]
        gh = ["gh", "attestation", "verify", *common, "--custom-trusted-root", args.root]
        ours = [args.binary, "verify", *common, "--root", args.root]
        for index in range(-1, len(text) if args.sweep else 0):
            changed = bytearray(text)
            if index >= 0:
                changed[index] ^= 1
            bundle.write_bytes(changed)
            if index < 0 or codes is None:
                g, detail = judge(gh)
            else:
                g, detail = codes[index], "cached"
            a, why = judge(ours)
            if g and not a:
                raise SystemExit(f"WRONG {args.bundle} offset {index} gh refused {detail}")
            if index < 0:
                print("original gh", g, "attested", a, why, flush=True)
                continue
            totals[g, a] += 1
            reasons[why] += int(not g and a)
            if a != g:
                print(index, g, a, why, flush=True)
            if index % 1000 == 999:
                print("checked", index + 1, flush=True)
    print("counts (gh, attested)", totals)
    for reason, count in reasons.most_common():
        if count:
            print(count, reason)


if __name__ == "__main__":
    main()

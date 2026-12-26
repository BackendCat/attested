"""The test cases of github.com/sigstore/sigstore-conformance that fit, against gh.

    python3 tests/conformance.py BINARY sigstore-conformance/test/assets/bundle-verify trusted_root.jsonl
"""
import collections
import json
from pathlib import Path
import sys

from damaged import judge


binary, directory, root = sys.argv[1:]
directory = Path(directory)
repo = "sigstore-conformance/extremely-dangerous-public-oidc-beacon"
workflow = ".github/workflows/extremely-dangerous-oidc-beacon.yml"
ref = "refs/heads/main"
totals = collections.Counter()
for bundle in sorted(directory.glob("*/bundle.sigstore.json")):
    case = bundle.parent
    expected = int(case.name.endswith("_fail"))
    if (case / "key.pub").exists():
        totals["managed key"] += 1
        continue
    if (case / "identity").exists() or (case / "issuer").exists():
        totals["different identity"] += 1
        continue
    try:
        data = json.loads(bundle.read_bytes())
    except ValueError:
        data = {}
    if "messageSignature" in data:
        totals["message signature"] += 1
        continue
    file = case / "artifact"
    if not file.exists():
        file = directory / "a.txt"
    trust = case / "trusted_root.json"
    if not trust.exists():
        trust = root
    common = [file, "--bundle", bundle, "--repo", repo]
    g, detail = judge(["gh", "attestation", "verify", *common, "--custom-trusted-root",
                       trust, "--signer-workflow", repo + "/" + workflow, "--source-ref", ref])
    a, why = judge([binary, "verify", *common, "--root", trust,
                    "--workflow", workflow, "--ref", ref])
    if a == 0 and g != 0:
        sys.exit(f"WRONG {case.name} {detail}")
    print(case.name, expected, g, a, why)
    totals[expected, g, a] += 1
print(totals)

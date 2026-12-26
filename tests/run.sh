#!/bin/bash
# tests/run.sh PROGRAM: the tests of the built program with real records, and gh beside it. Needs gh with a login or GH_TOKEN, git, and
# a network. What is downloaded is read and never run. tests/releases.py is not in here, since it fetches over 1 GB.
set -euo pipefail
program=$(realpath "$1")
tests=$(cd "$(dirname "$0")" && pwd)
work=$(mktemp -d)
trap 'rm -rf "${work:?}"' EXIT
cd "$work"
python3 -I "$tests/refused/inputs.py" "$program"
gh release download v0.2.1 --repo BackendCat/turnabout --pattern turnabout
gh attestation download turnabout --repo BackendCat/turnabout > /dev/null
gh attestation trusted-root > trusted_root.jsonl
git init -q conformance
git -C conformance fetch -q --depth 1 https://github.com/sigstore/sigstore-conformance c1624868f2fc2ad15a67159304d70e8d74703294
git -C conformance checkout -q FETCH_HEAD

export PYTHONDONTWRITEBYTECODE=1
python3 "$tests/readme.py" "$program"
python3 "$tests/cli.py" "$program" turnabout sha256:*.jsonl trusted_root.jsonl
python3 "$tests/conformance.py" "$program" conformance/test/assets/bundle-verify trusted_root.jsonl | tail -n 1
python3 "$tests/damaged.py" "$program" turnabout sha256:*.jsonl BackendCat/turnabout trusted_root.jsonl --every "${EVERY:-50}"

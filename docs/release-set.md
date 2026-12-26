# Check a release folder with gh

A digest can be right for the wrong machine. A copy of jq-linux-amd64
called jq-linux-arm64 still has a signed digest. Check both fields
of the same signed subject and the complete list of names.

Use a private, unchanged staging directory. Keep the bundle and trusted
root outside it. Get the expected names, repository, workflow, tag and
commit independently. This example checks three files from
[jq 1.8.2](https://github.com/jqlang/jq/releases/tag/jq-1.8.2).
Download jq-attestation.json from that release. Prepare roots.jsonl with
`gh attestation trusted-root > roots.jsonl` on a trusted computer.

Run this with Python 3.11 or later and [gh](https://cli.github.com/manual/gh_attestation_verify).
The check works offline. A nonzero exit means stop.

```python
import hashlib, json, os, stat, subprocess

folder = "stage"
names = ["jq-linux-amd64", "jq-linux-arm64", "jq-linux64"]
repo, workflow = "jqlang/jq", ".github/workflows/ci.yml"
tag, commit = "jq-1.8.2", "34f7186b86743a083a589741b6cea95293524108"

if not names or sorted(os.listdir(folder)) != sorted(names):
    raise SystemExit("missing, duplicate or unexpected name")
for name in names:
    path = os.path.abspath(os.path.join(folder, name))
    if not stat.S_ISREG(os.lstat(path).st_mode):
        raise SystemExit(f"expected a regular file at {name!r}")
    with open(path, "rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    verified = subprocess.check_output([
        "gh", "attestation", "verify", path, "--repo", repo,
        "--signer-workflow", repo + "/" + workflow,
        "--source-ref", "refs/tags/" + tag, "--source-digest", commit,
        "--bundle", "jq-attestation.json", "--custom-trusted-root", "roots.jsonl",
        "--predicate-type", "https://slsa.dev/provenance/v1", "--format", "json"])
    if not any(s["name"] == name and s["digest"].get("sha256") == digest
               for v in json.loads(verified)
               for s in v["verificationResult"]["statement"]["subject"]):
        raise SystemExit(f"no signed name and digest for {name!r}")
print("All expected files match.")
```

Two names for the same bytes work when both appear with that digest.
Hidden files count. Links to other paths and subdirectories fail the
regular file check. The expected list can be a subset of a release.
The folder must contain exactly that list. For multiple statements use
a bundle file with one JSON object per line. Keep the folder unchanged
through installation. A change between reads can invalidate this check.
This recipe relies on gh and Python. The Rattle proofs cover the
[attested command](guarantees.md).

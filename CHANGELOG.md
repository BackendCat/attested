# Changelog

## 0.1.0 - not released

The first version. [docs/guarantees.md](docs/guarantees.md) lists what it promises, and what holds each promise.

- `attested verify` checks a file against the build provenance that GitHub Actions signed for it, without a network. `--repo` and one of `--tag`
  and `--ref` are required. The verdict marks what was asked and what was not.
- It reads the files as `gh attestation download` and `gh attestation trusted-root` write them, and as curl gets them from GitHub's API and
  Sigstore's repository.
- Other records are refused by their name: GitHub's record of a release, RFC 3161 timestamps, Rekor v2, workflows of another repository.
- The library has `review::verify`, `review::verdict` and `hashing`.

# Changelog

## 0.2.2 - 2026-12-26

- The crate at `@attested//third_party/coilson` can now be used alongside the Matrix JSON reader.
  Change direct source imports from `coilson::` to `attested_coilson::`.
  The Bazel label stays the same.

## 0.2.1 - 2026-12-26

- Add optional unproved archives for Apple silicon, Intel Macs, ARM64 Linux
  and older x86-64 Linux processors. See [installation](docs/portable.md).
- The proved x86-64 Linux archive ships independently.

## 0.2.0 - 2026-12-26

- Save public GitHub records with `attested-batch fetch`. Check all named downloads offline with `attested-batch verify`. This separate Bash script uses the same single-file verifier and leaves its output intact.
- The README includes a GitHub Action pinned to the single-file 0.1.0 release.

## 0.1.1 - 2026-12-26

The archive includes the README, its documents and an offline example. Verify the vintage 0.1.0 download against its GitHub record and the Sigstore root from the day it was signed. See examples/README.md.

Attested now uses passhash for file and certificate digests. The verification rules stay the same.
Use passhash 0.3.0 and Ratchet 0.4.1 in the root module.

## 0.1.0 - 2026-12-26

The first version. [docs/guarantees.md](docs/guarantees.md) lists what it promises, and what holds each promise.

- `attested verify` checks a file against the build provenance that GitHub Actions signed for it, without a network. `--repo` and one of `--tag`
  and `--ref` are required. The verdict marks what was asked and what was not.
- It reads the files as `gh attestation download` and `gh attestation trusted-root` write them, and as curl gets them from GitHub's API and
  Sigstore's repository.
- Other records are refused by their name: GitHub's record of a release, RFC 3161 timestamps, Rekor v2, workflows of another repository.
- The library has `review::verify`, `review::verdict` and `hashing`.

# What is read, and what is refused

## Records

The bundle file is what `gh attestation download FILE --repo OWNER/NAME` writes: one Sigstore bundle on each line. One bundle in a file of its own works too, and so does the answer of
`https://api.github.com/repos/OWNER/NAME/attestations/sha256:HASH`. The whole file must
parse first. A cut-off JSON line or a GitHub response with only a URL for
one of the bundles stops the check. Among the records read, the first match
gives the verdict. If none matches, each gets a reason.

| Record | Here | gh 2.105.0 |
| --- | --- | --- |
| Build provenance `https://slsa.dev/provenance/v1`, public repository, bundle v0.3, Rekor v1 | checked | checked |
| The same, signed by a workflow of another repository (a reusable one) | refused | with `--signer-workflow` or `--signer-repo` |
| The same, private repository: RFC 3161 timestamp, GitHub's own Sigstore instance | refused | checked |
| The same on Rekor v2 | refused | checked |
| GitHub's own record of a release, `https://in-toto.io/attestation/release/v0.2` | refused: it names no workflow | `gh release verify` |
| Another statement, such as an SPDX list | refused | with `--predicate-type` |
| A signature over a file by cosign, or with a key of its own | refused | refused: that is for `cosign verify-blob` |

In a look at the newest release of 87 projects on 2026-12-26, 28 had the first kind, 12 had only GitHub's record, and 2 of the 28 were signed by a workflow of
another repository.

A record has no room for surprises: a field that Sigstore's format v0.3 doesn't have refuses it, and so does a name that stands twice. The signed statement may have
more fields, but no name twice.

## Stricter than gh

gh takes these, and `attested` refuses them:

- a build from a pull request, when no ref is asked for;
- a certificate without a commit, without an issuer in its newer field, or with two names;
- a certificate for a workflow that could also sign certificates;
- a log entry in a tree of Sigstore's log that isn't known here, or with another size than the signed one;
- base64 with bits set that belong to no byte.

## Limits

| What | Limit |
| --- | --- |
| FILE | none. It is hashed in parts and not kept, at 400 to 500 MB a second on two computers |
| Bundle file, root file | 1 MiB each |
| Records in a bundle file | 30 |
| JSON | 128 levels, 256 fields in an object |
| Authorities, certificate logs, logs in the root file | 8 each |
| Hashes in the path of a tree | 64 |
| Repository, workflow, ref, number | 1024 printable ASCII characters each |
| Paths | 4095 bytes |

30 genuine records that don't fit take 0.7 seconds, the slowest that was found. No bundle took over 32 MiB of memory. Keys are P-256 and P-384.

## Compared with others

Each script in `tests/` stops at the first record that gh refuses and this program takes. None was found.

| Script | What | Both yes | Both no | Only gh yes |
| --- | --- | ---: | ---: | ---: |
| `releases.py` | 76 releases of 35 projects, 2026-12-26 | 57 | 16 | 3, over the limit of 128 MiB that FILE had then |
| `made.py` | 79 mistakes and forgeries with made-up keys | 15 | 54 | 10 |
| `damaged.py` | one bit changed in every fourth byte of a real record | 0 | 2639 | 11 |
| `conformance.py` | 15 cases of [sigstore-conformance](https://github.com/sigstore/sigstore-conformance) that state how a file was built | 1 | 14 | 0 |

`releases.py` also asks six wrong questions for each release: another tag, a fork, another workflow, commit or number, and a changed file. None got a yes. Two
of the three large files were checked again without the limit, and one of 1.7 GiB. All three were taken. Two of the 14 in the last row are good records, and their suite wants a yes. One is on
Rekor v2 and one has an older format. gh refused them too, since they don't name the repository that was asked for.

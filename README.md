# attested

Draft offline verifier for GitHub Actions build provenance on x86-64
Linux. Check a download before installing it. The workflow can sign
arbitrary bytes. A valid signature alone says nothing about their safety.

## Verify a file

[Fetch the bundle and public root](docs/trust.md) on a connected machine.
Keep the root separate from the download. No root is built in. Without
`--root`, the program reads `/etc/attested/trusted_root.json`.

```sh
attested verify FILE --bundle BUNDLE --repo OWNER/NAME \
  [--workflow PATH] [--ref REF] [--commit SHA] [--repo-id NUMBER] [--root trusted_root.json]
```

For example, in a private directory with only the turnabout download
and its bundle, check the release tag, workflow and commit together.

```sh
attested verify turnabout --bundle sha256:*.jsonl --repo BackendCat/turnabout \
  --workflow .github/workflows/release.yml --ref refs/tags/v0.2.1 \
  --commit 0b47561d7def77b03f946543caca8f191e0d8950 --repo-id 1510269663 \
  --root /etc/attested/trusted_root.json
```

Get expected values independently of the bundle. Matching is exact,
including case. Use a full source ref and a 40-digit lower-case hex
commit. A repository number helps detect reuse of a name. Omitting
`--workflow` accepts any signing workflow in this repository. Omitting
`--ref` allows side branches and tags. A `refs/pull/` ref always needs
an explicit match. Check the trigger and runner too. A pull request
target job can run on the base branch.

| Exit | Meaning |
| --- | --- |
| 0 | A matching statement covers the SHA-256 of the file read to EOF. All verdict bytes were written to stdout. |
| 1 | Refused. See stderr for the failed check. |
| 2 | Open, read, size or output error. Discard any partial output. |
| 3 | Wrong use. See the synopsis on stderr. |

Use the exit status in scripts. Keep the checked bytes protected through
installation. The verdict includes the digest, signer, source, subject
name and signed log time in Unix seconds. The subject name can differ
from the local filename. An omitted optional certificate field prints
`<absent>`. Long or non-printable values are withheld.

See [verification](docs/verification.md) for supported formats, bounds,
proof scope and comparisons with gh and sigstore-conformance.

## Build and library

In a Rattle workspace with passhash, ratchet, matrix_client and
[treelog](https://github.com/BackendCat/treelog) available, build
`@attested//cli:attested_cli`. Install the resulting binary as `attested`.
For the separate Wycheproof target generate the cases first. See
[third_party](third_party/README.md) for pins and notices.

- [review::verify](review/src/lib.rt) applies the CLI policy to byte slices.
- [sigstore](sigstore/src/lib.rt) accepts a digest, raw bundle and exact
  question. Supply the trusted checkpoint origin and root record indices
  yourself. `blob_from` supports messageSignature and hashedrekord.
- [attested](attested/src/lib.rt) accepts decoded evidence. Merkle
  siblings run from root to leaf. `Evidence.subject` counts SHA-256
  subjects only. Use `subject_name` for the name paired with that digest.

The [release tests](sigstore/src/tests.rt) give complete examples.
Library callers choose their own policy. In particular a missing
`Asked.branch` accepts any ref in the decoded verifier.

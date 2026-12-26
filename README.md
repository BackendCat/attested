# attested

Draft for an offline Sigstore verifier. The input is an artifact's
SHA-256 digest, a v0.3 bundle, a trusted root and an exact identity.
No network access or default trust anchors.

## Entry points

See [the release tests](sigstore/src/tests.rt) for complete inputs.

- `sigstore::attestation_from` takes the digest, bundle bytes, trusted
  root bytes, expected checkpoint origin, three zero-based positions
  and an `attested::Asked`. The positions select certificateAuthorities,
  ctlogs and tlogs, in that order. On success it returns the selected
  trust records and the evidence.
- `sigstore::blob_from` takes an `attested::Signer` with the exact issuer
  and URI or email. It checks messageSignature and hashedrekord.
- To use the same records again, call `trusted::select` once, then
  `sigstore::verify_attestation`, `sigstore::verify_lines` for GitHub
  JSONL, or `sigstore::verify_blob`. Each line stands alone.
- `attested::verify_attestation` and `attested::verify_blob` take decoded
  bundles. Merkle siblings here run from root to leaf.

Ask for `OWNER/NAME`, the whole workflow path such as
`.github/workflows/release.yml`, and the exact predicate type.
`branch: None` accepts any branch or tag. To require a release tag
pass the complete ref such as `refs/tags/v0.2.1`. The example release
has two runs, one from the tag and one from main.

## What the evidence means

The contracts in [attested](attested/src/lib.rt) have both directions
for a decoded bundle and selected keys. See [IsAttested and
IsSigned](attested/specs/Lib.antt). Acceptance ties the issuer and SCT,
identity, signature, entry, signed time and signed tree to the returned
bytes. A workflow attestation also has a matching subject and predicate
type. The subject index counts SHA-256 digests in statement order.

The [JSON entry points](sigstore/src/lib.rt) prove the success
direction. [Selected](trusted/specs/Lib.antt) relates the records to
the input root. The readers do not yet have a completeness proof.
A refusal returns None. The code signing profile is in
[issuance](issuance/specs/Lib.antt). The [tree theorem](merkle/specs/Tree.antt)
assumes distinct hashes for distinct inputs among the hashes involved.

Authenticate the root independently. Supply the full signed checkpoint
origin from trusted configuration. The log URL alone lacks the tree ID.
Trust the log for the time. There is no freshness, revocation or witness
check. An attestation says what the signer signed. The workflow may
sign any digest and repository names can change hands.

## Current limits

One MiB per bundle or trusted root. JSON depth 128. One leaf, one SCT,
one signature and one Rekor v1 entry. P-256 and P-384. DSSE with in-toto
Statement v1, or a SHA-256 message digest. No RFC 3161 check, including
when a timestamp accompanies the entry. Root times use UTC seconds
with optional three-digit milliseconds. Root keys and certificates use
padded Base64. Select one combination explicitly. No CLI yet.

## Build

The Rattle workspace supplies passhash, ratchet and matrix_client.
The library targets are `@attested//sigstore` and `@attested//attested`.
Test the corresponding `:sigstore_test` and `:attested_test` targets.
For the separate Wycheproof target generate its cases first. See
[third_party/README.md](third_party/README.md) for pins and notices.

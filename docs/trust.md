# Trust before verification

Use an authenticated copy of the public Sigstore root. There is no
built-in root. Without `--root` the command opens
`/etc/attested/trusted_root.json`. Keep it under administrator control.
Never take this file from the artifact publisher or the download
directory. A replacement root can authorize a different signer.

On a trusted, connected machine with gh and jq, in a private directory,
fetch the root and the bundles separately. Check both exit statuses.
Transfer the root to the verifier over an authenticated channel.

```sh
gh attestation trusted-root | jq -esc 'map(select(any(.tlogs[]?; .baseUrl == "https://rekor.sigstore.dev"))) | if length == 1 then .[0] else error("expected one public root") end' > trusted_root.json
gh attestation download FILE --repo OWNER/NAME
```

Use a shell with `set -o pipefail`. The second command writes
`sha256:DIGEST.jsonl`. See [trusted-root](https://cli.github.com/manual/gh_attestation_trusted-root)
and [download](https://cli.github.com/manual/gh_attestation_download).
Refresh before each offline session. The snapshot has no trustworthy
fetch date. There is **no enforced maximum age**. The file timestamp
can change on copy. The checks use key intervals at signed times.
An old copy could miss a withdrawal or a rotation. If current trust
is required, defer installation until you can refresh. Shipping a frozen
root would have the same problem. Online TUF refresh belongs to gh.

For the public v1 log the program pairs key ID
`wNI9atQGlz+VWfO6LRygH4QUfY/8W4RFwiT5i5WRgB0=` with either
`rekor.sigstore.dev - 4550998590437189948` or the retired
`rekor.sigstore.dev - 1193050959916656506`. The ID comes from the
public root. The current and retired tree IDs were checked independently at
[the log](https://rekor.sigstore.dev/api/v1/log) on 2026-12-26.
The URL alone omits the tree ID. The bundle can select between the two pins.
Accepting any name from it would
let the claimant choose a tree. A new tree, even under the same key,
needs a reviewed change here and in the program. No check of consistency
between log views or of present repository ownership is made.

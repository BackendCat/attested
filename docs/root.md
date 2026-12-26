# The root file

`gh attestation trusted-root > trusted_root.jsonl` writes two lines: the public keys of Sigstore's public instance, and those of GitHub's own
instance for private repositories. `attested` uses the first and passes over the second. The file as gh writes it is right, nothing has to be cut out.

## What you trust by it

gh has a list of Sigstore's key holders built in. On 2026-12-26 it had five, and three of them have to sign each change of the list and of the
keys. gh gets the present keys from Sigstore, checks these signatures and that they haven't expired, and writes the file. So by that command you trust the gh on
that computer and that no three of the holders work against you. After that, you trust whoever can write the file.

- Make it on a computer that you trust, not on the one that gave you the download. Never take it from the page of the project.
- Carry it over a way that nobody else can write to. For everybody on a machine: `/etc/attested/trusted_root.jsonl`, owned by root. The program looks there
  without `--root`.

## Without gh

```sh
curl -fo trusted_root.json https://raw.githubusercontent.com/sigstore/root-signing/main/targets/trusted_root.json
```

This is the file from which Sigstore makes what gh fetches, and it was the same on 2026-12-26. curl checks no signature of the key holders. So you trust the
connection, GitHub, and who can push to that repository. GitHub is trusted already, since it names the workflows. Still, one false answer is enough here to make
every later check worthless. Where you can, make the file with gh once and copy it.

The record needs no such care: whoever changes it gets a refusal. GitHub answers 60 such questions an hour without a login.

## A new one

Without a network gh writes nothing and ends with status 1, and the shell has emptied the old file before that. The program refuses an empty one, so every check
fails until the next try. For a script:

```sh
gh attestation trusted-root > trusted_root.new && mv trusted_root.new trusted_root.jsonl
```

## An old one

Nothing in the file says how old it is. Between February 2023 and December 2026 Sigstore changed it seven times, last on 2025-09-22.

| What happened since | What an old file does |
| --- | --- |
| Nothing | It works, also after years. Records of old releases stay good |
| Sigstore added a key or an authority | New releases are refused, and the message says to fetch a new root |
| Sigstore withdrew a key because it was stolen | **The old file still trusts it.** Who has the key can make records for any project |
| Sigstore opened a new tree of its log | New releases are refused by this version of the program, with any root file. The message says so |

Against the third row there is only a new file. The program compares the date of the file with the time that the log signed. If the file was last written 90 days or
more before that, a warning comes with the yes. It doesn't see a file that was copied without its date (`cp -p`, `scp -p` and `rsync -t` keep it), and it doesn't see that both
are old. A rule that is easy to keep: fetch the root file together with each batch of downloads.

## The two trees

Sigstore's log signs with one key for all its trees. The program knows two: `rekor.sigstore.dev - 4550998590437189948`, which is in use, and
`rekor.sigstore.dev - 1193050959916656506`, which was closed. They were read from the [log itself](https://rekor.sigstore.dev/api/v1/log) on 2026-12-26. No option adds
one, since a record can't be allowed to choose the tree that vouches for it.

# What is copied, and from where

All three are under Apache-2.0. The licence lies in each folder, and only coilson has a NOTICE. Every file that isn't in a table is as it was there. Every changed file says so
in its first lines.

The proofs came with the code, and `bazel build` checks them again here. What they show for this program: the arithmetic of ECDSA, the reader of
certificates and the reader of JSON do what their `specs/` folders say. Whether these folders say what the standards say was read by people.

## exograph

- From: https://github.com/bigthonk/exograph, commit 8f98e09245db7552a2be5c3d8576f72434e62238, the folders `exo_bignum`, `exo_der` and `exo_ecdsa` in `rattle/rt/crates/`.
- For: ECDSA on P-256 and P-384.
- Holders besides its authors: Anthropic PBC and Mario Carneiro, for files in `exo_ecdsa/proofs/Solver/`. Their headers are there.

| Changed | How |
| --- | --- |
| `BUILD.bazel` in each | no tests, no Rust, labels of this repository |
| `src/lib.rt` in each | without the lines that name test modules |

## hognose

- From: https://github.com/gersh/hognose, commit 3bba19948c59e448bb7b1aa10838268468efab90, the folder `x509`.
- For: reading a certificate. Its check of chains for TLS isn't here: `parts/issuance` does that for signing code. Nothing of the files there that are
  under other licences was taken.

| Changed | How |
| --- | --- |
| `x509/src/lib.rt`, `specs/Lib.antt`, `proofs/Lib.antt`, `proofs/Invariants.antt`, `BUILD.bazel` | only the reader of certificates is left |
| `x509/src/ext.rt`, `x509/specs/Cert.antt` | a certificate has to be for signing code, where it was for TLS servers |

## coilson

- From: https://github.com/iluebbe/coilson, commit 21ad7073eb4210c91eb3564391a5488dfbb6db36, the folder `coilson`.
- For: reading JSON.

| Changed | How |
| --- | --- |
| `BUILD.bazel` | Public visibility and a distinct crate name for use beside Matrix. |
| Files under `src`, `proofs` and `specs` that refer to `Rattle.coilson` | The import path now starts with `Rattle.attested_coilson`. |
| `LICENSE`, `NOTICE` | unchanged, from one folder higher |

## Not in these folders

- [hashing](../hashing/src/lib.rt) re-exports SHA-256 and certificate signatures use SHA-384 from [passhash](https://github.com/BackendCat/passhash) 0.3.0, a port of `sha2` 0.11.3 of
  [RustCrypto](https://github.com/RustCrypto/hashes), MIT or Apache-2.0. Its [notice](../hashing/licenses/sha2-MIT) is beside it.
- The file calls and their proofs in `cli` follow [unsatcert](https://github.com/BackendCat/unsatcert), MIT, by the same author.
- passhash, ratchet and treelog are fetched by the build, and have their own notices. `tools/licenses.sh` collects all of them for a release.
- [Wycheproof](https://github.com/C2SP/wycheproof), Apache-2.0, at cb2308fa39a7451e03405ef4796d62dc9924d82d: `tests/wycheproof/generate.py` makes tests of it. None of its files is here.

## To compare

```sh
git clone https://github.com/gersh/hognose && git -C hognose checkout 3bba19948c59e448bb7b1aa10838268468efab90
diff -r hognose/x509 third_party/hognose/x509
```

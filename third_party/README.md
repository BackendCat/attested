# What is copied, and from where

The source column is relative to the pinned tree in each heading.
Each row inherits that heading's licence and notice. Paths here start
in the directory named by the heading. The upstream references to
tests, notes and sibling crates describe the original tree.

## exograph

[bigthonk/exograph at 8f98e09245db7552a2be5c3d8576f72434e62238](https://github.com/bigthonk/exograph/tree/8f98e09245db7552a2be5c3d8576f72434e62238).
Apache-2.0. See [exograph/LICENSE](exograph/LICENSE).
No separate NOTICE applies to these files.

The ECDSA verifier uses the arithmetic and DER readers from the same tree.
All three retain their specifications and proofs. The embedded AnTT
solver files retain Copyright 2026 Anthropic PBC, except Poly.antt,
Copyright (c) 2018 Mario Carneiro. All rights reserved. The individual
headers, including the Apache-2.0 terms, remain in the files.

File | Source | Changes
---|---|---
`LICENSE` | `LICENSE` | None
`exo_bignum/BUILD.bazel` | `rattle/rt/crates/exo_bignum/BUILD.bazel` | Dropped test targets and Rust dependencies. Adjusted labels.
`exo_bignum/proofs/Bytes.antt` | `rattle/rt/crates/exo_bignum/proofs/Bytes.antt` | None
`exo_bignum/proofs/Elems.antt` | `rattle/rt/crates/exo_bignum/proofs/Elems.antt` | None
`exo_bignum/proofs/Forms.antt` | `rattle/rt/crates/exo_bignum/proofs/Forms.antt` | None
`exo_bignum/proofs/Horner.antt` | `rattle/rt/crates/exo_bignum/proofs/Horner.antt` | None
`exo_bignum/proofs/Invariants/Bytes.antt` | `rattle/rt/crates/exo_bignum/proofs/Invariants/Bytes.antt` | None
`exo_bignum/proofs/Invariants/Elems.antt` | `rattle/rt/crates/exo_bignum/proofs/Invariants/Elems.antt` | None
`exo_bignum/proofs/Invariants/Facts.antt` | `rattle/rt/crates/exo_bignum/proofs/Invariants/Facts.antt` | None
`exo_bignum/proofs/Invariants/Loops.antt` | `rattle/rt/crates/exo_bignum/proofs/Invariants/Loops.antt` | None
`exo_bignum/proofs/Invariants/Math.antt` | `rattle/rt/crates/exo_bignum/proofs/Invariants/Math.antt` | None
`exo_bignum/proofs/Invariants/Newton.antt` | `rattle/rt/crates/exo_bignum/proofs/Invariants/Newton.antt` | None
`exo_bignum/proofs/Invariants/Reading.antt` | `rattle/rt/crates/exo_bignum/proofs/Invariants/Reading.antt` | None
`exo_bignum/proofs/Invariants/Steps.antt` | `rattle/rt/crates/exo_bignum/proofs/Invariants/Steps.antt` | None
`exo_bignum/proofs/Invariants/Values.antt` | `rattle/rt/crates/exo_bignum/proofs/Invariants/Values.antt` | None
`exo_bignum/proofs/Invariants.antt` | `rattle/rt/crates/exo_bignum/proofs/Invariants.antt` | None
`exo_bignum/proofs/Lib.antt` | `rattle/rt/crates/exo_bignum/proofs/Lib.antt` | None
`exo_bignum/proofs/Limbs.antt` | `rattle/rt/crates/exo_bignum/proofs/Limbs.antt` | None
`exo_bignum/proofs/Modulus.antt` | `rattle/rt/crates/exo_bignum/proofs/Modulus.antt` | None
`exo_bignum/proofs/Mont.antt` | `rattle/rt/crates/exo_bignum/proofs/Mont.antt` | None
`exo_bignum/proofs/New.antt` | `rattle/rt/crates/exo_bignum/proofs/New.antt` | None
`exo_bignum/proofs/Power.antt` | `rattle/rt/crates/exo_bignum/proofs/Power.antt` | None
`exo_bignum/proofs/Square.antt` | `rattle/rt/crates/exo_bignum/proofs/Square.antt` | None
`exo_bignum/specs/Lib.antt` | `rattle/rt/crates/exo_bignum/specs/Lib.antt` | None
`exo_bignum/src/lib.rt` | `rattle/rt/crates/exo_bignum/src/lib.rt` | Removed test module declarations.
`exo_bignum/src/limbs.rt` | `rattle/rt/crates/exo_bignum/src/limbs.rt` | None
`exo_bignum/src/modulus.rt` | `rattle/rt/crates/exo_bignum/src/modulus.rt` | None
`exo_der/BUILD.bazel` | `rattle/rt/crates/exo_der/BUILD.bazel` | Dropped test targets and Rust dependencies. Adjusted labels.
`exo_der/proofs/Calendar.antt` | `rattle/rt/crates/exo_der/proofs/Calendar.antt` | None
`exo_der/proofs/Invariants.antt` | `rattle/rt/crates/exo_der/proofs/Invariants.antt` | None
`exo_der/proofs/Lemmas.antt` | `rattle/rt/crates/exo_der/proofs/Lemmas.antt` | None
`exo_der/proofs/Lib.antt` | `rattle/rt/crates/exo_der/proofs/Lib.antt` | None
`exo_der/proofs/Position.antt` | `rattle/rt/crates/exo_der/proofs/Position.antt` | None
`exo_der/proofs/RoundTrip.antt` | `rattle/rt/crates/exo_der/proofs/RoundTrip.antt` | None
`exo_der/proofs/Time.antt` | `rattle/rt/crates/exo_der/proofs/Time.antt` | None
`exo_der/specs/Lib.antt` | `rattle/rt/crates/exo_der/specs/Lib.antt` | None
`exo_der/src/encode.rt` | `rattle/rt/crates/exo_der/src/encode.rt` | None
`exo_der/src/lib.rt` | `rattle/rt/crates/exo_der/src/lib.rt` | Removed test module declarations.
`exo_der/src/reader.rt` | `rattle/rt/crates/exo_der/src/reader.rt` | None
`exo_der/src/tag.rt` | `rattle/rt/crates/exo_der/src/tag.rt` | None
`exo_der/src/time.rt` | `rattle/rt/crates/exo_der/src/time.rt` | None
`exo_der/src/values.rt` | `rattle/rt/crates/exo_der/src/values.rt` | None
`exo_ecdsa/BUILD.bazel` | `rattle/rt/crates/exo_ecdsa/BUILD.bazel` | Dropped test targets and Rust dependencies. Adjusted labels.
`exo_ecdsa/proofs/Accept.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Accept.antt` | None
`exo_ecdsa/proofs/Add.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Add.antt` | None
`exo_ecdsa/proofs/Assoc.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Assoc.antt` | None
`exo_ecdsa/proofs/AssocIds.antt` | `rattle/rt/crates/exo_ecdsa/proofs/AssocIds.antt` | None
`exo_ecdsa/proofs/Bits.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Bits.antt` | None
`exo_ecdsa/proofs/Bytes.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Bytes.antt` | None
`exo_ecdsa/proofs/Certs.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Certs.antt` | None
`exo_ecdsa/proofs/Cong.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Cong.antt` | None
`exo_ecdsa/proofs/Curves.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Curves.antt` | None
`exo_ecdsa/proofs/Dbl.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Dbl.antt` | None
`exo_ecdsa/proofs/Elems.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Elems.antt` | None
`exo_ecdsa/proofs/Fermat.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Fermat.antt` | None
`exo_ecdsa/proofs/Field.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Field.antt` | None
`exo_ecdsa/proofs/Fp.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Fp.antt` | None
`exo_ecdsa/proofs/Group.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Group.antt` | None
`exo_ecdsa/proofs/Invariants/Loops.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Invariants/Loops.antt` | None
`exo_ecdsa/proofs/Invariants.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Invariants.antt` | None
`exo_ecdsa/proofs/Kat.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Kat.antt` | None
`exo_ecdsa/proofs/Ladder.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Ladder.antt` | None
`exo_ecdsa/proofs/Lib.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Lib.antt` | None
`exo_ecdsa/proofs/Multiples.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Multiples.antt` | None
`exo_ecdsa/proofs/Order.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Order.antt` | None
`exo_ecdsa/proofs/Pocklington.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Pocklington.antt` | None
`exo_ecdsa/proofs/Primes.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Primes.antt` | None
`exo_ecdsa/proofs/Scalar.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Scalar.antt` | None
`exo_ecdsa/proofs/ScalarLoop.antt` | `rattle/rt/crates/exo_ecdsa/proofs/ScalarLoop.antt` | None
`exo_ecdsa/proofs/Slopes.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Slopes.antt` | None
`exo_ecdsa/proofs/Solver/Algebra.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Solver/Algebra.antt` | None
`exo_ecdsa/proofs/Solver/Exponent.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Solver/Exponent.antt` | None
`exo_ecdsa/proofs/Solver/Facts.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Solver/Facts.antt` | None
`exo_ecdsa/proofs/Solver/FieldLaws.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Solver/FieldLaws.antt` | None
`exo_ecdsa/proofs/Solver/Groebner.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Solver/Groebner.antt` | None
`exo_ecdsa/proofs/Solver/Ideal.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Solver/Ideal.antt` | None
`exo_ecdsa/proofs/Solver/Inverse.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Solver/Inverse.antt` | None
`exo_ecdsa/proofs/Solver/Laws.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Solver/Laws.antt` | None
`exo_ecdsa/proofs/Solver/Numbers/F.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Solver/Numbers/F.antt` | None
`exo_ecdsa/proofs/Solver/Numbers/N.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Solver/Numbers/N.antt` | None
`exo_ecdsa/proofs/Solver/Numbers/Q.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Solver/Numbers/Q.antt` | None
`exo_ecdsa/proofs/Solver/Numbers/Z.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Solver/Numbers/Z.antt` | None
`exo_ecdsa/proofs/Solver/Numbers.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Solver/Numbers.antt` | None
`exo_ecdsa/proofs/Solver/Poly.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Solver/Poly.antt` | None
`exo_ecdsa/proofs/Solver/Ring.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Solver/Ring.antt` | None
`exo_ecdsa/proofs/Solver/RingLaws.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Solver/RingLaws.antt` | None
`exo_ecdsa/proofs/Solver/SemifieldLaws.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Solver/SemifieldLaws.antt` | None
`exo_ecdsa/proofs/Solver/Settings.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Solver/Settings.antt` | None
`exo_ecdsa/proofs/Solver/Value.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Solver/Value.antt` | None
`exo_ecdsa/proofs/Solver.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Solver.antt` | None
`exo_ecdsa/proofs/Verdict.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Verdict.antt` | None
`exo_ecdsa/proofs/Verify.antt` | `rattle/rt/crates/exo_ecdsa/proofs/Verify.antt` | None
`exo_ecdsa/specs/Der.antt` | `rattle/rt/crates/exo_ecdsa/specs/Der.antt` | None
`exo_ecdsa/specs/Ecdsa.antt` | `rattle/rt/crates/exo_ecdsa/specs/Ecdsa.antt` | None
`exo_ecdsa/specs/Jacobian.antt` | `rattle/rt/crates/exo_ecdsa/specs/Jacobian.antt` | None
`exo_ecdsa/specs/Lib.antt` | `rattle/rt/crates/exo_ecdsa/specs/Lib.antt` | None
`exo_ecdsa/specs/Multiples.antt` | `rattle/rt/crates/exo_ecdsa/specs/Multiples.antt` | None
`exo_ecdsa/specs/Primality.antt` | `rattle/rt/crates/exo_ecdsa/specs/Primality.antt` | None
`exo_ecdsa/specs/Verify.antt` | `rattle/rt/crates/exo_ecdsa/specs/Verify.antt` | None
`exo_ecdsa/src/der.rt` | `rattle/rt/crates/exo_ecdsa/src/der.rt` | None
`exo_ecdsa/src/lib.rt` | `rattle/rt/crates/exo_ecdsa/src/lib.rt` | Removed test module declarations.
`exo_ecdsa/src/point.rt` | `rattle/rt/crates/exo_ecdsa/src/point.rt` | None

## hognose

[gersh/hognose at 3bba19948c59e448bb7b1aa10838268468efab90](https://github.com/gersh/hognose/tree/3bba19948c59e448bb7b1aa10838268468efab90).
Apache-2.0. See [hognose/LICENSE](hognose/LICENSE).
No separate NOTICE applies to these files.

We use SHA-384 and the X.509 field reader. The TLS chain, bundled trust
anchors and host name checks are outside this copy. The reader alone
does not establish trust or require that a signing purpose be present.

File | Source | Changes
---|---|---
`LICENSE` | `LICENSE` | None
`crypto/BUILD.bazel` | `crypto/BUILD.bazel` | None
`crypto/proofs/Invariants.antt` | `crypto/proofs/Invariants.antt` | Kept only the SHA-512 family and its proof support.
`crypto/proofs/Lib.antt` | `crypto/proofs/Lib.antt` | Kept only the SHA-512 family and its proof support.
`crypto/proofs/Lists.antt` | `crypto/proofs/Lists.antt` | None
`crypto/proofs/Sha512.antt` | `crypto/proofs/Sha512.antt` | None
`crypto/specs/Lib.antt` | `crypto/specs/Lib.antt` | Kept only the SHA-512 family and its proof support.
`crypto/specs/Sha512.antt` | `crypto/specs/Sha512.antt` | None
`crypto/src/lib.rt` | `crypto/src/lib.rt` | Kept only the SHA-512 family and its proof support.
`crypto/src/sha512.rt` | `crypto/src/sha512.rt` | None
`x509/BUILD.bazel` | `x509/BUILD.bazel` | Removed the chain verifier dependency on crypto.
`x509/proofs/Invariants.antt` | `x509/proofs/Invariants.antt` | Kept only certificate reading and its proof support.
`x509/proofs/Lib.antt` | `x509/proofs/Lib.antt` | Kept only certificate reading and its proof support.
`x509/specs/Cert.antt` | `x509/specs/Cert.antt` | Replaced TLS serverAuth by codeSigning in the purpose check.
`x509/specs/Der.antt` | `x509/specs/Der.antt` | None
`x509/specs/Lib.antt` | `x509/specs/Lib.antt` | Kept only certificate reading and its proof support.
`x509/src/cert.rt` | `x509/src/cert.rt` | None
`x509/src/der.rt` | `x509/src/der.rt` | None
`x509/src/ext.rt` | `x509/src/ext.rt` | Replaced TLS serverAuth by codeSigning in the purpose check.
`x509/src/lib.rt` | `x509/src/lib.rt` | Kept only certificate reading and its proof support.
`x509/src/time.rt` | `x509/src/time.rt` | None

## Test inputs

[Wycheproof](https://github.com/C2SP/wycheproof/tree/cb2308fa39a7451e03405ef4796d62dc9924d82d/testvectors_v1)
is Apache-2.0. No vector files are vendored. Run
`python3 tests/wycheproof/generate.py PATH/TO/testvectors_v1` before
building the test package. The generator checks both file digests and
writes one test per case. It reads the uncompressed point, message,
DER signature and expected decision. The library computes the hash.

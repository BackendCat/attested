"""Mistakes and forgeries that no real release shows, with made-up keys.

    tests/made.sh             builds it, with the pins of the made-up log
    python3 tests/made.py PROGRAM [--gh]

Makes an authority, two logs and a GitHub certificate for each case, asks the
program, and compares the status and the words. With --gh it asks gh as well
and stops if gh refuses what the program takes. Needs python3-cryptography.
"""
import base64
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec

ORIGIN = "made.example - 77"
TIME = 1798200000  # 2026-12-25T12:00:00Z
FILE = b"made-up program, linux\n"
GITHUB = "https://github.com/"
ISSUER = "https://token.actions.githubusercontent.com"
RELEASE = ".github/workflows/release.yml"
TAG = "refs/tags/v1"
MAIN = "refs/heads/main"
PAYLOAD_TYPE = "application/vnd.in-toto+json"


def b64(data):
    return base64.b64encode(data).decode()


def sha(data):
    return hashlib.sha256(data).digest()


def compact(value):
    return json.dumps(value, separators=(",", ":")).encode()


# DER

def der(tag, *parts):
    body = b"".join(parts)
    size = len(body)
    if size < 128:
        return bytes([tag, size]) + body
    length = size.to_bytes((size.bit_length() + 7) // 8, "big")
    return bytes([tag, 128 + len(length)]) + length + body


def seq(*parts):
    return der(48, *parts)


def utf8(text):
    return der(12, text.encode())


def oid(dotted):
    first, second, *rest = map(int, dotted.split("."))
    out = bytes([first * 40 + second])
    for number in rest:
        digits = [number & 127]
        while number := number >> 7:
            digits.append(128 | number & 127)
        out += bytes(reversed(digits))
    return der(6, out)


def extension(dotted, value, critical=False):
    return seq(oid(dotted), der(1, b"\xff") if critical else b"", der(4, value))


def uri(text):
    return der(134, text.encode())


# Keys and authorities

def key(seed):
    return ec.derive_private_key(int.from_bytes(sha(seed), "big"), ec.SECP256R1())


def spki(k):
    return k.public_key().public_bytes(
        serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)


def sign(k, message):
    return k.sign(message, ec.ECDSA(hashes.SHA256()))


def key_id(k):
    return hashlib.sha1(spki(k)).digest()


ROOT, INTERMEDIATE, CT_LOG, LOG, OTHER = (
    key(s) for s in (b"made root", b"made inter", b"made ct", b"made rekor", b"other"))
ECDSA = seq(oid("1.2.840.10045.4.3.2"))
CODE_SIGNING = extension("2.5.29.37", seq(oid("1.3.6.1.5.5.7.3.3")))
CA_USE = extension("2.5.29.15", b"\x03\x02\x01\x06", True)


def name(common):
    return seq(*(der(49, seq(oid(o), der(19, v))) for o, v in
                 (("2.5.4.10", b"sigstore.dev"), ("2.5.4.3", common))))


def body_of(serial, issuer, start, end, subject, k, extensions):
    return seq(der(160, der(2, b"\x02")), der(2, b"\x01" + sha(serial)[:15]), ECDSA, issuer,
               seq(der(23, start.encode()), der(23, end.encode())), subject, spki(k),
               der(163, seq(*extensions)))


def certificate(body, k):
    return seq(body, ECDSA, der(3, b"\0" + sign(k, body)))


def own_id(k):
    return extension("2.5.29.14", der(4, key_id(k)))


def issuer_id(k):
    return extension("2.5.29.35", seq(der(128, key_id(k))))


ROOT_CERT = certificate(body_of(
    b"r", name(b"made"), "250101000000Z", "351231000000Z", name(b"made"), ROOT,
    [CA_USE, extension("2.5.29.19", seq(der(1, b"\xff")), True), own_id(ROOT)]), ROOT)
INTERMEDIATE_CERT = certificate(body_of(
    b"i", name(b"made"), "250101000000Z", "351230000000Z", name(b"made-intermediate"), INTERMEDIATE,
    [CA_USE, CODE_SIGNING, extension("2.5.29.19", seq(der(1, b"\xff"), der(2, b"\0")), True),
     own_id(INTERMEDIATE), issuer_id(ROOT)]), ROOT)


def leaf(c, k):
    old = {1: ISSUER, 2: c["trigger"], 3: c["commit"], 4: "release", 5: c["repo"], 6: c["ref"]}
    new = {8: ISSUER, 9: GITHUB + c["signer"], 10: c["commit"], 11: c["runner"], 12: GITHUB + c["repo"],
           13: c["commit"], 14: c["ref"], 15: c["repo_id"], 16: GITHUB + c["repo"].split("/")[0],
           17: "200", 18: GITHUB + c["starter"], 19: c["commit"], 20: c["trigger"],
           21: GITHUB + c["repo"] + "/actions/runs/1/attempts/1", 22: "public"}
    claims = {n: utf8(v) for n, v in new.items()} | c.get("claims", {})
    base = "1.3.6.1.4.1.57264.1."
    names = c.get("names", seq(uri(GITHUB + c["signer"])))
    extensions = [
        extension("2.5.29.15", c.get("key_usage", b"\x03\x02\x07\x80"), True),
        c.get("extended_usage", CODE_SIGNING), own_id(k), issuer_id(INTERMEDIATE),
        extension("2.5.29.17", names, True),
        *(extension(base + str(n), v.encode()) for n, v in old.items()),
        *(extension(base + str(n), v) for n, v in claims.items() if v is not None),
        *c.get("more", [])]

    def body(extensions):
        return body_of(c["name"].encode(), name(b"made-intermediate"), c.get("start", "261225115500Z"),
                       c.get("end", "261225120500Z"), c.get("subject_name", seq()), k, extensions)

    before = body(extensions)
    stamp = c.get("ct_time", TIME - 300) * 1000
    message = (b"\0\0" + stamp.to_bytes(8, "big") + b"\0\x01" + sha(spki(c.get("ct_issuer", INTERMEDIATE)))
               + len(before).to_bytes(3, "big") + before + b"\0\0")
    signature = sign(c.get("ct_key", CT_LOG), message)
    sct = (b"\0" + sha(spki(CT_LOG)) + stamp.to_bytes(8, "big") + b"\0\0\x04\x03"
           + len(signature).to_bytes(2, "big") + signature)
    scts = len(sct).to_bytes(2, "big") + sct
    scts = len(scts).to_bytes(2, "big") + scts
    extensions.append(extension("1.3.6.1.4.1.11129.2.4.2", der(4, scts)))
    return certificate(body(extensions), c.get("issuer_key", INTERMEDIATE))


def pem(cert):
    text = b64(cert)
    lines = "".join(text[i:i + 64] + "\n" for i in range(0, len(text), 64))
    return f"-----BEGIN CERTIFICATE-----\n{lines}-----END CERTIFICATE-----\n".encode()


def subject(name, data):
    return {"name": name, "digest": {"sha256": sha(data).hex()}}


def bundle(c):
    k = key(b"leaf " + c["name"].encode())
    cert = leaf(c, k)
    statement = {"_type": "https://in-toto.io/Statement/v1", "subject": [subject("program-linux", FILE)],
                 "predicateType": "https://slsa.dev/provenance/v1",
                 "predicate": {"buildDefinition": {"buildType": "made"}, "runDetails": {"builder": {"id": "made"}}}}
    payload = c.get("statement", compact)(statement)
    signed = c.get("encoding", lambda p: f"DSSEv1 {len(PAYLOAD_TYPE)} {PAYLOAD_TYPE} {len(p)} ".encode() + p)
    signature = sign(c.get("signing_key", k), signed(payload))
    envelope = {"payload": b64(payload), "payloadType": PAYLOAD_TYPE, "signatures": [{"sig": b64(signature)}]}
    record = compact({"apiVersion": "0.0.1", "kind": "dsse", "spec": {
        "envelopeHash": {"algorithm": "sha256", "value": sha(json.dumps(envelope).encode()).hex()},
        "payloadHash": {"algorithm": "sha256", "value": sha(payload).hex()},
        "signatures": [{"signature": b64(signature), "verifier": b64(pem(cert))}]}})
    sibling = sha(b"\0sibling")
    head = sha(b"\x01" + sha(b"\0" + record) + sibling)
    log_id = sha(spki(LOG))
    note = f'{c.get("origin", ORIGIN)}\n{c.get("size", 2)}\n{b64(head)}\n'
    time = c.get("time", TIME)
    promise = compact({"body": b64(record), "integratedTime": time, "logID": log_id.hex(), "logIndex": 1000})
    note_signature = b64(log_id[:4] + sign(c.get("note_key", LOG), note.encode()))
    entry = {
        "logIndex": "1000", "logId": {"keyId": b64(log_id)},
        "kindVersion": {"kind": "dsse", "version": "0.0.1"}, "integratedTime": str(c.get("told_time", time)),
        "inclusionPromise": {"signedEntryTimestamp": b64(sign(c.get("promise_key", LOG), promise))},
        "inclusionProof": {"logIndex": "0", "rootHash": b64(head), "treeSize": "2", "hashes": [b64(sibling)],
                           "checkpoint": {"envelope": f"{note}\n\u2014 made.example {note_signature}\n"}},
        "canonicalizedBody": b64(record)}
    made = {"mediaType": "application/vnd.dev.sigstore.bundle.v0.3+json",
            "verificationMaterial": {"certificate": {"rawBytes": b64(cert)}, "tlogEntries": [entry]},
            "dsseEnvelope": envelope}
    if "after" in c:
        c["after"](made, made["verificationMaterial"], entry, envelope)
    return made


def trusted_root():
    valid = {"start": "2025-01-01T00:00:00Z"}

    def log(k, url):
        return {"baseUrl": url, "hashAlgorithm": "SHA2_256", "logId": {"keyId": b64(sha(spki(k)))},
                "publicKey": {"rawBytes": b64(spki(k)), "keyDetails": "PKIX_ECDSA_P256_SHA_256", "validFor": valid}}

    chain = [{"rawBytes": b64(c)} for c in (INTERMEDIATE_CERT, ROOT_CERT)]
    return {"mediaType": "application/vnd.dev.sigstore.trustedroot+json;version=0.1",
            "tlogs": [log(LOG, "https://made.example")], "ctlogs": [log(CT_LOG, "https://ct.made.example")],
            "certificateAuthorities": [{"subject": {"organization": "sigstore.dev", "commonName": "made"},
                                        "uri": "https://ca.made.example", "certChain": {"certificates": chain},
                                        "validFor": valid}],
            "timestampAuthorities": []}


CASES = []


def case(label, status, words, ask=("--tag", "v1"), repo="made/tool", ref=TAG, trigger="push", **changes):
    c = dict(name=label, status=status, words=words, ask=ask, repo=repo, ref=ref, trigger=trigger,
             signer=f"{repo}/{RELEASE}@{ref}", starter=f"{repo}/{RELEASE}@{ref}", commit="11" * 20,
             runner="github-hosted", repo_id="100")
    CASES.append(c | changes)


def edit(change):
    """A change of the statement before it is signed."""
    def text(statement):
        change(statement)
        return compact(statement)
    return text


def after(change):
    """A change of the finished bundle: whole, material, log entry, envelope."""
    return change


def swapped(part):
    """One part from another genuine bundle of the same project."""
    def change(whole, material, entry, envelope):
        other = bundle(dict(CASES[0], name="swapped", commit="77" * 20))
        its = other["verificationMaterial"]
        if part == "certificate":
            material["certificate"] = its["certificate"]
        elif part == "entry":
            material["tlogEntries"] = its["tlogEntries"]
        elif part == "envelope":
            whole["dsseEnvelope"] = other["dsseEnvelope"]
        else:
            entry[part] = its["tlogEntries"][0][part]
    return change


ANY = ("--ref", "any")
ON_MAIN = ("--ref", MAIN)
OTHER_NAME = f"https://github.com/evil/tool/{RELEASE}@{TAG}"
OWN_NAME = f"https://github.com/made/tool/{RELEASE}@{TAG}"

# What a careless question meets.
case("the release", 0, ["asked      --ref refs/tags/v1"])
case("the release, all asked", 0, ["asked      --repo-id 100"],
     ("--tag", "v1", "--workflow", "release.yml", "--commit", "11" * 20, "--repo-id", "100"))
case("an old release as the new one", 1, ["'refs/tags/v2'", "another version"], ("--tag", "v2"))
case("an old release, any ref", 0, ["not asked  --ref refs/tags/v1"], ANY)
case("a fork", 1, ["fork/tool", "a fork"], ANY, repo="fork/tool")
case("a pull request, any ref", 1, ["pull request"], ANY, ref="refs/pull/7/merge", trigger="pull_request")
case("a pull request, asked by its ref", 0, ["told       trigger: pull_request", "is no tag"],
     ("--ref", "refs/pull/7/merge"), ref="refs/pull/7/merge", trigger="pull_request")
case("a pull request on the target", 0, ["told       trigger: pull_request_target"], ON_MAIN, ref=MAIN,
     trigger="pull_request_target")
case("a side branch, any ref", 0, ["not asked  --ref refs/heads/side", "is no tag"], ANY, ref="refs/heads/side")
case("a side branch, asked for a tag", 1, ["is no tag"], ref="refs/heads/side")
case("a branch with the name of a tag", 1, ["'refs/heads/refs/tags/v1'"], ref="refs/heads/refs/tags/v1")
case("another workflow", 1, ["nightly.yml"], ("--tag", "v1", "--workflow", "release.yml"),
     signer=f"made/tool/.github/workflows/nightly.yml@{TAG}")
case("another workflow, not asked", 0, ["not asked  --workflow .github/workflows/nightly.yml"],
     signer=f"made/tool/.github/workflows/nightly.yml@{TAG}")
case("a workflow of another repository", 1, ["workflow of another repository"],
     signer=f"made/shared/{RELEASE}@{TAG}")
case("started by another workflow", 0, ["comment-bot.yml"], ON_MAIN, ref=MAIN, trigger="issue_comment",
     starter=f"made/tool/.github/workflows/comment-bot.yml@{MAIN}")
case("a self-hosted runner", 0, ["told       runner: self-hosted"], ON_MAIN, ref=MAIN, runner="self-hosted")
case("a renamed repository, by the new name", 1, ["had this name then"], repo="made/old-name")
case("a name that changed hands", 0, ["not asked  --repo-id 999"], repo_id="999")
case("a name that changed hands, number asked", 1, ["'100'", "'999'"], ("--tag", "v1", "--repo-id", "100"),
     repo_id="999")
case("a certificate without a number", 1, ["has none"], ("--tag", "v1", "--repo-id", "100"), claims={15: None})
case("a statement about several files", 0, ["name of the file: program-linux"],
     statement=edit(lambda s: s["subject"].insert(0, subject("program-windows", b"other"))))
case("a statement about another file", 1, ["this record is about another file."],
     statement=edit(lambda s: s.update(subject=[subject("program-windows", b"other")])))
case("a statement that tells another commit", 0, ["--commit " + "11" * 20], statement=edit(
    lambda s: s["predicate"]["buildDefinition"].update(resolvedDependencies=[{"digest": {"gitCommit": "99" * 20}}])))

# The certificate.
case("two names, the other second", 1, [], names=seq(uri(OWN_NAME), uri(OTHER_NAME)))
case("two names, the other first", 1, [], names=seq(uri(OTHER_NAME), uri(OWN_NAME)))
case("a name of another project", 1, [], names=seq(uri(OTHER_NAME)))
case("a name with a zero byte", 1, [], names=seq(uri(OWN_NAME + "\0.evil")))
case("bytes behind the name", 1, [], names=seq(uri(OWN_NAME)) + b"\x05\0")
case("a DNS name", 1, [], names=seq(der(130, OWN_NAME.encode())))
case("an issuer with a longer name", 1, [], claims={8: utf8(ISSUER + "/evil")})
case("no issuer", 1, [], claims={8: None})
case("no source repository", 1, [], claims={12: None})
case("another source repository", 1, [], claims={12: utf8(GITHUB + "evil/tool")})
case("no ref", 1, [], claims={14: None})
case("a ref that contradicts the name", 1, [], claims={14: utf8(MAIN)})
case("no commit", 1, ["names no commit"], claims={13: None})
case("no trigger and no runner", 0, ["trigger: <absent>", "runner: <absent>"], claims={11: None, 20: None})
case("two refs", 1, [], more=[extension("1.3.6.1.4.1.57264.1.14", utf8("refs/heads/side"))])
case("an unknown critical extension", 1, [], more=[extension("1.3.6.1.4.1.99999.1", b"\x05\0", True)])
case("a certificate before its time", 1, [], start="261225120001Z")
case("a certificate after its time", 1, [], end="261225115959Z")
case("the last second", 0, [], end="261225120000Z")
case("the first second", 0, [], start="261225120000Z")
case("a leaf that may sign certificates", 1, [], key_usage=b"\x03\x02\x02\x84")
case("a leaf for servers", 1, [], extended_usage=extension("2.5.29.37", seq(oid("1.3.6.1.5.5.7.3.1"))))
case("a leaf that says it is an authority", 1, [], more=[extension("2.5.29.19", seq(der(1, b"\xff")), True)])
case("issued by another authority", 1, ["forged, or the root file is old"], issuer_key=OTHER)
case("issued by the root key", 1, [], issuer_key=ROOT)

# The logs.
case("certificate log: another key", 1, ["signed for the certificate"], ct_key=OTHER)
case("certificate log: another issuer", 1, [], ct_issuer=ROOT)
case("certificate log: before the key's time", 1, [], ct_time=1700000000)
case("log: the time signed by another key", 1, ["signature on the time"], promise_key=OTHER)
case("log: another time told than signed", 1, [], told_time=TIME + 1)
case("log: before the authority's time", 1, ["no authority for the time"], time=1700000000)
case("log: after the certificate ended", 1, [], time=TIME + 301)
case("log: the tree signed by another key", 1, ["proof"], note_key=OTHER)
case("log: another tree of the same key", 1, [], origin="made.example - 78")
case("log: another size than signed", 1, [], size=3)

# The statement and the envelope.
case("signed by another key", 1, ["signature on the statement"], signing_key=OTHER)
case("signature over the bare payload", 1, [], encoding=lambda p: p)
case("signature for another type", 1, [], encoding=lambda p: f"DSSEv1 10 text/plain {len(p)} ".encode() + p)
case("two lists of files", 1, [], statement=lambda s: compact(s).replace(
    b'"subject":', b'"subject":[{"name":"x","digest":{"sha256":"' + b"0" * 64 + b'"}}],"subject":', 1))
case("a digest under a wrong name", 1, [],
     statement=edit(lambda s: s["subject"][0].update(digest={"sha512": sha(FILE).hex()})))
case("a digest only in a note", 1, [], statement=edit(lambda s: s.update(
    subject=[subject("x", b"other") | {"annotations": {"digest": {"sha256": sha(FILE).hex()}}}])))
case("text behind the statement", 1, [], statement=lambda s: compact(s) + b"{}")
case("another kind of statement", 1, ["https://spdx.dev/Document"],
     statement=edit(lambda s: s.update(predicateType="https://spdx.dev/Document")))
for part in ("certificate", "entry", "envelope", "inclusionPromise", "inclusionProof"):
    case(f"{part} of another bundle", 1, [], after=swapped(part))
case("two signatures", 1, [], after=after(lambda w, m, e, d: d["signatures"].append(d["signatures"][0])))
case("two log entries", 1, [], after=after(lambda w, m, e, d: m["tlogEntries"].append(e)))
case("no log entry", 1, [], after=after(lambda w, m, e, d: m.update(tlogEntries=[])))
case("no signed time", 1, [], after=after(lambda w, m, e, d: e.pop("inclusionPromise")))
case("no proof of the log", 1, [], after=after(lambda w, m, e, d: e.pop("inclusionProof")))
case("another place in the tree", 1, [], after=after(lambda w, m, e, d: e["inclusionProof"].update(logIndex="1")))
case("another number of the entry", 1, [], after=after(lambda w, m, e, d: e.update(logIndex="1001")))
case("a field nobody knows", 1, [], after=after(lambda w, m, e, d: w.update(somethingNew={"must": True})))


def check_dates(binary, tmp):
    root = tmp / "root.jsonl"
    (tmp / "bundle.jsonl").write_bytes(compact(bundle(CASES[0])))
    threshold = TIME - 90 * 86400
    for stamp, days in [(-1, (TIME + 1) // 86400), (threshold, 90), (threshold + 0.5, 0), (TIME + 1, 0)]:
        os.utime(root, (stamp, stamp))
        result = subprocess.run([binary, "verify", "program", "--bundle", "bundle.jsonl", "--repo", "made/tool",
                                 "--root", root, "--tag", "v1"], cwd=tmp, capture_output=True, timeout=60)
        assert result.returncode == 0 and result.stdout.startswith(b"GitHub Actions signed"), (stamp, result)
        if days:
            assert f"warning: the root file was last written {days} days before".encode() in result.stderr, result
        else:
            assert not result.stderr, result
    os.utime(root)


def main():
    binary = Path(sys.argv[1]).resolve()
    with_gh = "--gh" in sys.argv[2:]
    faults = []
    stricter = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        (tmp / "program").write_bytes(FILE)
        (tmp / "root.jsonl").write_bytes(compact(trusted_root()) + b"\n")
        check_dates(binary, tmp)
        for c in CASES:
            (tmp / "bundle.jsonl").write_bytes(compact(bundle(c)) + b"\n")
            asked = ["program", "--bundle", "bundle.jsonl", "--repo", "made/tool"]

            def run(*command):
                return subprocess.run(command, cwd=tmp, capture_output=True, text=True, timeout=60)

            ours = run(binary, "verify", *asked, "--root", "root.jsonl", *c["ask"])
            text = ours.stdout + ours.stderr
            if ours.returncode != c["status"] or any(w not in text for w in c["words"]) \
                    or bool(ours.stdout) != (ours.returncode == 0):
                faults.append(c["name"])
                print("FAULT", c["name"], ours.returncode, text)
            if not with_gh:
                continue
            options = dict(zip(c["ask"][::2], c["ask"][1::2]))
            command = ["gh", "attestation", "verify", *asked, "--custom-trusted-root", "root.jsonl"]
            if "--tag" in options:
                command += ["--source-ref", "refs/tags/" + options["--tag"]]
            elif options["--ref"] != "any":
                command += ["--source-ref", options["--ref"]]
            if "--workflow" in options:
                command += ["--signer-workflow", "made/tool/" + RELEASE]
            if "--commit" in options:
                command += ["--source-digest", options["--commit"]]
            theirs = run(*command)
            if theirs.returncode and not ours.returncode:
                faults.append(c["name"])
                print("WRONG: only gh refuses", c["name"], theirs.stderr)
            if ours.returncode and not theirs.returncode:
                stricter.append(c["name"])
    print(f"{len(CASES)} cases, {len(faults)} faults")
    if with_gh:
        print("only gh says yes:", *stricter, sep="\n  ")
    sys.exit(bool(faults))


if __name__ == "__main__":
    main()

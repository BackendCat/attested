"""Exercise the shipped verifier with damaged files. No signing keys or network."""
from pathlib import Path
import subprocess
import sys
import tempfile

program = Path(sys.argv[1]).resolve()
# Just enough metadata to reach the bundle reader. The key ID is the
# public log identifier from review. The empty objects confer no trust.
header = (b'{"certificateAuthorities":[{}],"ctlogs":[{}],"tlogs":['
          b'{"baseUrl":"https://rekor.sigstore.dev","logId":'
          b'{"keyId":"wNI9atQGlz+VWfO6LRygH4QUfY/8W4RFwiT5i5WRgB0="}}]}')
answer = b'{"attestations":[{"bundle":{}}]}'
cases = [
    ("root and response exchanged", answer, header, "no line of it is for Sigstore"),
    ("wrong log in the root", header.replace(b"rekor.", b"other."), answer, "no line of it has the key"),
    ("cut second line", header, b'{}\n{"mediaType":', "line 2 of the bundle file is not JSON"),
    ("second bundle missing", header, answer[:-2] + b',{"bundle_url":"https://made.invalid/2"}]}',
     "a record in it is only an address"),
    ("escaped duplicate field", header, br'{"attestations":[{"bundle":{},"\u0062undle":{}}]}',
     "names a field twice"),
]
with tempfile.TemporaryDirectory() as folder:
    d = Path(folder)
    (d / "tool").write_bytes(b"made-up download")
    for damage, root, bundle, reason in cases:
        (d / "root").write_bytes(root)
        (d / "record").write_bytes(bundle)
        result = subprocess.run([program, "verify", "tool", "--repo", "made/tool", "--tag", "v1",
                                 "--root", "root", "--bundle", "record"],
                                cwd=d, capture_output=True, text=True, timeout=10)
        assert result.returncode == 1 and not result.stdout, (damage, result)
        assert result.stderr.startswith("attested: REFUSED: ") and reason in result.stderr, (damage, result)
        print(damage, result.returncode, result.stderr.strip())

# Security

## What counts

attested decides whether a download may be trusted, on records that a stranger can write. A report is wanted for:

- a yes for a file, a repository, a ref, a workflow, a commit or a number that the certificate doesn't name;
- a yes for a record that gh refuses with the same question, or whose certificate, logs, signature and statement don't belong together;
- a line of the verdict that says more than is true, such as `asked` for what nobody asked;
- status 0 without the whole verdict on the output;
- a text from a record that changes what the terminal shows of the rest, or that looks like a verdict;
- a record that makes the program crash, or that costs more than [the limits](docs/formats.md#limits) allow;
- an old root file that brings no warning though its date is 90 days or more before the signature;
- a definition in a `specs/` folder that isn't what its standard says, or a theorem that is empty or rests on an axiom.

Not a vulnerability, since [the list of promises](docs/guarantees.md#what-we-do-not-promise) says it: a harmful file that the right workflow signed, a root file that somebody
else could write, and a withdrawn key in an old root file. A hole in GitHub's or Sigstore's services belongs to
[GitHub](https://github.com/security) or [Sigstore](https://github.com/sigstore/.github/blob/main/SECURITY.md), and one in Rattle's compiler or in AnTT to
[Rattle](https://github.com/anthropics/rattle).

## How to report

Use "Report a vulnerability" on the Security tab of the repository, which is private. Please do not open a public issue before there is a
fix. Say the version, what you called, and what you saw, and add the record and the root file: both are public data.

Only the latest release (0.2.2) is maintained.

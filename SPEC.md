# DataGenerator: specification and trace

Status: requirements, test cases and code, committed in that order. Requirements first, test cases next, code last, each in its own commit, so the order check of the trace tool can prove the order from history.

The trace tool is helm-toolbox `tools/requirements-as-specs/trace/trace.py` (its own spec is `SPEC.md` beside it). Run it on a full clone of this repository:

```
python -I trace.py --repo <this clone> --record <helm-toolbox>/records/his-messages.jsonl --json out.json
```

## Requirements

Each requirement is one whole sentence of his. This repository is public, so his words are not written here: `spec/trace.json` names each sentence by its source message id, its place in that message (`quote_span`, character offsets) and its SHA-256 (`quote_sha256`), and each record entry by its id, time, where it is saved and the SHA-256 of his whole message. The trace check proves them against the private record in helm-toolbox (`records/his-messages.jsonl`, passed with `--record`).

| Id | Source | SHA-256 of his sentence (first 16) |
|----|----|----|
| DG-R01 | cmsg_014sRMa7YCd1Su9e2oYFRLuiEnX2jcHqaA9S464N7bmHzA | 78bc1c5cd077ecc9 |
| DG-R02 | cmsg_014sRMa7YCd1Su9e2oYFRLuiEnX2jcHqaA9S464N7bmHzA | 0ec9e574ac14aa9d |
| DG-R03 | cmsg_01NaNcKrc2fAuZ7CC9FRxm2aMJkhEJoPggBQvi664NnP2G | 9b08af644ae1ca69 |
| DG-R04 | cmsg_01NaNcKrc2fAuZ7CC9FRxm2aMJkhEJoPggBQvi664NnP2G | 36df3c9da419df7d |
| DG-R05 | HISMSG-239 | 1ef5dc840a287372 |
| DG-R06 | cmsg_01NaNcKrc2fAuZ7CC9FRxm2aEV5R7tVhbt1YyWPn2TxMWz | 4082a4a32c8a9e1d |
| DG-R07 | HISMSG-243 | 96741c508f7eadde |

### My readings (mine, not his words)

- D1 (DG-R03, DG-R04): this repository is one of his repositories, so every code line in it is checked by the trace tool.
- D2 (DG-R02): `.githooks/pre-push` runs the trace check on every commit being pushed and refuses the push on any gap. It finds the check through `HELM_TRACE_PY` (the path of trace.py in a helm-toolbox clone) and the private record through `HELM_TRACE_RECORD` (default: `records/his-messages.jsonl` in that clone); when either cannot be found the push is refused, because a push that skips the check is a push without proof of traceability. Turn it on in a clone with `git config core.hooksPath .githooks`.
- D3 (DG-R02, DG-R03): `.github/workflows/trace.yml` runs the tests and the trace check on every push and pull request, on the whole history. helm-toolbox is a private repository, so the workflow reads it with the secret `HELM_TOOLBOX_TOKEN`; without that secret the run fails and says so. It uses helm-toolbox `main`, so the check it runs is never older than the shared one.
- D4 (DG-R05): `retroactive_until` in the root trace.json is `9a3910b` (master when tracing began). Code last changed at or before it is traced afterwards: it still needs a marker, but is not held to the order check.
- D5 (DG-R06, DG-R07): requirements, test cases and code are committed in that order; every requirement is named by a test case and every test case by a use case.

## Code held for his decision

No sentence in his saved words describes what this program does. Searched: the Drive record of his messages (file 1i2sKKLDsED3ATd38fZ7I-fu59Z77sfkv, 351 messages) for "DataGenerator", "Data Generator", "data generator", "random string" and "ASCII": no message is about this program. So none of its lines can be traced to a requirement in his words, and none is removed. Each file below stays untraced (the trace check reports it) until he decides.

| File | Non-blank lines | Last changed | Held because |
|----|----|----|----|
| ConsoleApp1/Generator.cs | 73 | 264629b, 18 Jul 2017 (dboyerpd); first added 762fcf8 (Trent) | no requirement in his words |
| ConsoleApp1/Program.cs | 39 | 9a3910b, 18 Jul 2017 (dboyerpd); first added 762fcf8 (Trent) | no requirement in his words |
| ConsoleApp1/Properties/AssemblyInfo.cs | 32 | 762fcf8, 18 Jul 2017 (Trent) | no requirement in his words |

Not code for the trace tool (no code extension, no `#!`): README.md, .gitattributes, .gitignore, ConsoleApp1.sln, ConsoleApp1/App.config, ConsoleApp1/ConsoleApp1.csproj, this file, the trace.json files.

## Use cases

Listed in `spec/trace.json` (`use_cases`), UC-DG-01 to UC-DG-07.

## Test cases

In `tests/test_trace_setup.py`; run with `HELM_TRACE_PY=<helm-toolbox>/tools/requirements-as-specs/trace/trace.py python3 -m unittest discover -s tests -v` on a full clone.

| Id | Use case | Requirements | Expected |
|----|----|----|----|
| TC-DG-01 | UC-DG-01 | DG-R01, DG-R03, DG-R04 | Files with untraced lines at HEAD are exactly the files in the held table above; every other code file has 0 untraced lines. |
| TC-DG-02 | UC-DG-02 | DG-R02 | A commit with an untraced code line: the pre-push hook exits non-zero and prints UNTRACED. |
| TC-DG-03 | UC-DG-03 | DG-R02 | Requirement, test, code in order and traced: the hook exits 0 with TRACE PASS; a branch deletion exits 0. |
| TC-DG-04 | UC-DG-04 | DG-R02 | HELM_TRACE_PY unset, empty, or not a file, or HELM_TRACE_RECORD not a file: the hook exits non-zero and names the variable. |
| TC-DG-05 | UC-DG-05 | DG-R02, DG-R03 | The workflow runs on push and pull_request with fetch-depth 0, reads helm-toolbox main with HELM_TOOLBOX_TOKEN, runs the tests and trace.py with --record of helm-toolbox's private record; its secret step exits 1 without the secret and 0 with it. |
| TC-DG-06 | UC-DG-06 | DG-R05 | retroactive_until is 9a3910b, an ancestor of HEAD, has no trace.json, and is the parent of the first commit adding trace.json. |
| TC-DG-07 | UC-DG-07 | DG-R06, DG-R07 | At HEAD every gap the trace check reports (with --record) is UNTRACED in a held file: no ORDER, missing-test, reference or PUBLIC-FULL-TEXT gap. |

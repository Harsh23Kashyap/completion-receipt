# Completion Receipt

[Study website](https://harsh23kashyap.github.io/completion-receipt/)

A native prefix-checker investigation and a small browser tool, following **ChopChop: A Programmable Framework for Semantically Constraining the Output of Language Models** by Shaan Nagy, Timothy Zhou, Nadia Polikarpova and Loris D’Antoni (POPL 2026).

A prefix can have a valid continuation without being valid to end immediately. For example, `1+2` can become `1+21;`, while `1+2+` has already closed an even literal and cannot be repaired in this language. The application provides a shortest concrete completion and distinguishes those two questions.

## What actually ran

The documented native `popl-artifact` release is pinned at `7a88a5b67f4f1940cec18e7f9fb654bdbb73ee23`. The study uses its real lexer, parser, coinductive solver and realizability checker, with an authored conjunction of odd-literal and even-sum pruners. Author tracked source remains unchanged.

The fixed cohort contains all 1,555 strings of length0–4 over `0123+;` and 256 longer authored strings. Both partial and final queries ran in three arms and two collections: **21,732 logical queries**, including **9,200 actual native calls**. No language-model generation, TypeScript benchmark, egraph benchmark or GPU experiment was run.

| Arm, per collection | Expected Boolean answers | Exceptions | Native checker calls |
|---|---:|---:|---:|
| Native direct | 3,621 | 1 | 3,622 |
| Syntax first | 3,622 | 0 | 978 |
| Specialized exact-domain DFA | 3,622 | 0 | 0 |

Both collections have the same decision/witness/exception records after removing timings. The native exception occurs on the empty string with `final=True`: `LexerState.finalize` indexes the last item of an empty continuation tuple. A separate post-collection diagnostic records the source stack. This is a pinned API-boundary observation, not a refutation of the paper's theorem or evidence that its full model experiments fail.

**The registered primary remains withheld.** The protocol required agreement across all queries; the native exception failed that gate. Both original reports remain `complete:false` and `primary:null`. The post-collection investigation preserves these states rather than changing the analysis or recollecting favorable inputs.

Syntax-first filtering skipped 2,644 native calls per collection. Those are descriptive logical counts, not a completed primary or general speedup claim. Its query-time sums were 1.733 s versus 2.605 s native in first and 1.728 s versus 2.572 s fresh. The exact specialized control took roughly 4 ms and no native calls; it is the stronger simple control here. Setup is separate, and one Mac's cache/order/system effects were not isolated. This regular arithmetic language is much simpler than ChopChop's general target domains.

## What the application adds

Enter a prefix of up to 200 ASCII digits, plus signs and semicolons. A completed program must contain odd nonnegative decimal literals and an even total. Leading zeros are allowed. The browser computes whether a valid completion exists, whether the program can end now, and a shortest valid suffix. It traces the actual character-state transitions with finite user-started playback and static stepping.

The live engine is a specialized finite-state checker. It does not run native Python, an LLM, TypeScript or general semantic verification. Exact matches in the 1,811-case cohort expose separately saved native records, including the empty-final exception. Inputs outside that cohort are explicitly labeled browser-only. Local notes and exported receipts include input hashes and saved native source hashes where available. Nothing is uploaded.

An independent regular-expression/arithmetic oracle checks every complete witness and enumerates every shorter suffix. It confirms 471 positive prefix receipts with a maximum shortest suffix of 4 characters. The browser engine matches all 1,811 checked prefix decisions and witnesses. These finite-domain checks are not a proof for arbitrary grammars.

## Evidence

- `PROTOCOL.md`, `cohort.json`, `make_cohort.py`: registered before native scoring at `3dfbc79`.
- `FREEZE.json`: source/cohort/runner/checker hashes frozen at `1b76ad4`.
- `collect.py`, `native.py`, `domain.py`: native and specialized arms.
- `check_results.py`: original registered analysis, retained failure and null primary.
- `results/first`, `results/fresh`: complete raw records, exceptions, timing fields and execution states.
- `INVESTIGATION.md`, `audit_investigation.py`, `INVESTIGATION_CHECKED.json`: separately labeled post-collection source-bound investigation.
- `qa/*seal.json`: immutable collection and investigation hashes.
- `verify_release.py`: independent saved-outcome/projection checks without rewriting original reports.
- `test_browser_domain.mjs`: browser decisions match the checked saved arms; both native exceptions remain visible.

To check the saved release, run `python3 verify_release.py` and `node test_browser_domain.mjs`. These checks do not require model weights or the upstream checkout. A new native collection requires the documented upstream branch, Python 3.12 and the pinned dependencies, and must use a separate execution workspace because the supplied results are sealed. The runner deliberately refuses to overwrite a collection; its registered analysis exits nonzero on the retained empty-final exception.

## Sources and limits

[Paper](https://arxiv.org/abs/2509.00360v2) · [Pinned author release](https://github.com/timothytmzhou/chopchop/tree/7a88a5b67f4f1940cec18e7f9fb654bdbb73ee23) · [Primary artifact instructions](https://zenodo.org/records/17337963)

The paper already discusses fast syntactic filtering, approximate type pruning, regularity, termination limits and generation-distribution effects. This study implements a bounded extension of that direction; it does not claim those limitations are new. Full upstream source, model weights, Docker images and paper PDFs are excluded from this release. Attribution and the pinned source remain explicit.

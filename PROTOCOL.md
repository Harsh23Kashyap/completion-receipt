# Completion Receipt — prospective native prefix study

This study extends ChopChop's released prefix checker with a cheap syntax prefilter and a completion receipt. It asks whether an independently checked prefilter can avoid native semantic-checker work without changing decisions on a fixed workload. The paper already proposes fast syntactic filtering as future work; this is an implementation and bounded investigation of that direction, not a new general method or discovery of a paper bug.

Use the actual native core at popl-artifact7a88a5b67f4f1940cec18e7f9fb654bdbb73ee23. Author tracked source stays unchanged. The domain is the paper's introductory sum language, extended with a semicolon end marker from the native demo. A valid completed program contains nonnegative decimal literals separated by plus signs, every literal is odd, and their total is even (equivalently, an even number of odd literals). Leading zeros are allowed. The study inputs contain only ASCII decimal digits, plus and semicolon, no whitespace. Prefix viability permits an arbitrary finite continuation, not merely a fixed suffix budget. Prefix viability and validity at end-of-input are separate recorded outputs.

The arithmetic/AST pruner is authored using native regular-codata combinators: all-odd-literal pruning followed by the native demo's even-sum pruner. We do not modify the native solver or pretend this small domain represents TypeScript, egraphs or the LLM experiments. No model calls.

## Frozen cohort

All strings of length0 through4 over ordered alphabet0,1,2,3,+,;:1555cases. Add256 distinct longer strings from the frozen generator seed90300: variable-length decimal sums, proper prefixes, ended strings and inserted syntax errors; keep lengths5–200. Exact generator and saved cohort are frozen before native evaluation; no substitutions. The generated strings, not any native outcomes, determine membership. All1811cases run in each arm and collection. No survival-subset primary.

## Three arms

1. Native direct: actual released RealizabilityChecker on each input, both partial and final modes.
2. Syntax first: a small independently implemented syntax DFA rejects prefixes with no syntactically possible completion (or complete strings outside the grammar); otherwise calls the same native checker. No semantic shortcut in this arm.
3. Exact domain DFA: a separately implemented finite-state decision procedure tracks parser phase, last-literal parity and completed odd-literal-count parity. This strong domain-specific control checks both semantics and syntax without native calls. It is applicable only to this regular sum language, not general ChopChop grammars.

The DFA also finds a shortest valid suffix using finite-state breadth-first search. This is a useful concrete completion receipt, not an LLM generation result. A second independent oracle checks complete strings with a regular-expression parse and direct integer arithmetic. Every positive prefix receipt must parse and satisfy all constraints when joined to its suffix. Minimality is checked by independently enumerating all shorter suffixes over0,1,2,3,+,; (digits outside this alphabet can be replaced by0/1 preserving the relevant parity). This proof is domain-specific.

## Outcomes and checks

Primary: fraction of native calls avoided by syntax-first relative to native direct, across all1811partial plus1811final queries. This is logical checker-call count, not speedup. Required correctness gate: all native and filtered decisions agree with the exact domain oracle; otherwise report disagreement cases and withhold an improvement claim. Report partial/final disagreements separately, false acceptance/rejection, native-call counts, realized witness lengths, and all raw errors.

Also record per-query wall-clock times and initialization separately. First arm order native/syntax/DFA; fresh arm order DFA/syntax/native, each in a fresh process with the same ordered cohort and native caches initialized once per arm. Within each input run partial then final. These are descriptive timings on one Mac with cache/order/system-load effects, not a comparative hardware benchmark. No confidence interval for the finite authored census. Fresh decisions and witnesses must replay exactly; timings are expected to differ and cannot be pooled or selected by favorable sign.

Independent checker must reconstruct the cohort, native-call counts, all oracle decisions, witness validity/minimality and any aggregate timing arithmetic from raw records. No result is written before all processes end. A1800second per-arm cap preserves partial output and withholds the full primary. Retain failures, do not tune the cohort, grammar, pruner or prefilter after outcomes. Separate feasibility fixtures are excluded.

Application planned: enter a prefix, distinguish can-continue from can-end, inspect its AST/lexical boundary, see a concrete shortest completion and export a source-bound receipt. The browser's specialized DFA is clearly labeled; saved native evidence supports the study but the page does not secretly run Python, a language model, TypeScript or a general theorem prover.

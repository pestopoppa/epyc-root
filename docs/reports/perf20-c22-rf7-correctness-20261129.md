# Exact C22 RF7 correctness windows, 2026-11-29

**Latest disposition.** Both subsequent full matrices completed. PREC2 and PREC0 each passed 94/102; OFF and RF1 each passed 102/102. The same eight headers failed in the later matched corpus. The separate historical eight-case PREC0 probe passed on its own inputs. RF7 receives no timing or fold. [PREC2 full result](../../artifacts/analysis/v11-currentboot-20261128/rf7-prec2-native/README.md) · [PREC0 full result](../../artifacts/analysis/v11-currentboot-20261128/rf7-prec0-full-native/README.md) · [Historical eight-case probe](../../artifacts/analysis/v11-currentboot-20261128/rf7-prec0-native/README.md)

## Initial 03:29 UTC checkpoint

The full OFF/RF1/RF7 PREC2 matrix is **INCOMPLETE**: all102 occurrences per arm are unexecuted. Two actual MI210 readiness visits passed the single seeded32K/width8 case, with exact compiled image/loaded libraries, live KFD/nonzeroVRAM, thread affinity and retirement. They are not the full numerical gate. Retain exact C22; no RF7 timing or deployment follows.

| Attempt | Recorded outcome |
|---|---|
| Original port10595 | Six eval cases were mistakenly deduplicated against the separate perf inventory. Readiness selected0/0; no comparison. |
| Registration successor5333392c0 | Only four skip lines removed; CUDA TU unchanged. Full CPU97.7s/HIP192.0s, linkage/manifests and compiled102 occurrences/101unique verified. Seed42 pinned. Readiness guard stopped ROCr helper affinity escape before comparison. |
| r3, explicit ROCr affinity0 | Actual readiness1/1 PASS. Direct launch stopped before START: deployed child_birth is a decimal string, guard expected int. |
| r4, birth-schema repair | Actual readiness1/1 PASS. Direct launch stopped before START: metadata caller was pinned toCPU29; native region-lock inherits caller affinity. No operator launched. |

The last owned GPU/launcher tree retired03:29:25Z. Parent independently verified all eight captured model/operator/supervisor/arbiter PIDs absent and KFD empty. Final direct prelaunch summary retains each102-case multiplicity as UNEXECUTED. The offline next repair normalizes the direct job mask after real admission, and eight controls including a real Linux affinity migration pass; it remains unpublished. No further GPU retry is booked. [Lossless attempt evidence](../../artifacts/analysis/v11-currentboot-20261128/perf20-screen/rf7-ce6-attempts/README.md).

Separately, retained-trace arithmetic already closes standalone PREC2 +20% timing: optimistic selectable319.467ms saving vs419.785–421.529ms required. This is a trace-conditioned source ceiling, not measured served performance. [Derivation](../../artifacts/analysis/v11-currentboot-20261128/perf20-screen/rf7-prec2-bound/README.md). The numerical matrix was open at this initial checkpoint; the later full results above supersede that status.

Next: the kernel owner retains the incumbent attention routes and the failed RF7 cases for any future diagnosis.

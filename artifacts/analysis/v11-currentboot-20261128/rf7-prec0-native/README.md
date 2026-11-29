# Exact C22 RF7 PREC0 singleton recurrence check

All eight historical case labels passed the new fixed singleton check. Each case ran as three fresh processes. OFF_A, OFF_B and PREC0 each passed all eight unchanged 0.0005 NMSE and nonfinite CPU comparisons. No counterexample was observed in these 24 comparisons. The standalone 32K width-eight PREC0 readiness run passed separately.

The historical full-suite input bytes are unavailable. Each new singleton used suite seed 42 and the same filtered index zero across its three arms. The observed result applies to this input construction and these eight labels. The historical FAIL and the independent full PREC2 FAIL_CLOSED remain filed. This result carries no broader qualification, speed or deployment decision.

| Q heads | KV heads | Padded KV | Query width | Masked tail | OFF_A | OFF_B | PREC0 |
|---:|---:|---:|---:|---:|---|---|---|
| 24 | 4 | 4096 | 2 | 300 | PASS | PASS | PASS |
| 24 | 4 | 4096 | 5 | 300 | PASS | PASS | PASS |
| 16 | 2 | 4096 | 2 | 300 | PASS | PASS | PASS |
| 16 | 2 | 4096 | 5 | 300 | PASS | PASS | PASS |
| 24 | 2 | 4096 | 2 | 300 | PASS | PASS | PASS |
| 24 | 4 | 16384 | 10 | 23 | PASS | PASS | PASS |
| 24 | 4 | 8192 | 6 | 77 | PASS | PASS | PASS |
| 16 | 2 | 16384 | 4 | 41 | PASS | PASS | PASS |

All cases use F32 Q, Q8_0 K/V, F16 causal masks, head dimension 256 and one sequence. The source is `5333392c0ea712a8160ecbfd4bb2e8520ac71227` above exact C22 `ce6fcbbde1ee58f165283fbfe74910f47bb2efba`.

The keeper admitted R2 on exclusive MI210 plus NUMA3 primary CPUs 88–95 and siblings 184–191. Each operator ran on 184–191. The verifier checked the exact argv and effective route environment, positive per-process route marker, executable and mapped HIP, ggml, ggml-base, ggml-CPU and ROCr inodes, captured PID and birth, nonzero bound-device VRAM, and two spaced KFD-empty observations after every process. The keeper ended rc 0 at 15:40:40 UTC on November 29, 2026, following native start at 15:40:09. Captured processes were absent, KFD was empty and the grant had been removed at handback.

R1 passed the one-case readiness check and stopped before any native operator after its controller rejected the keeper's row-local state directory. R2 bound that exact native namespace and used the same numerical protocol. The predecessor was filed SUPERSEDED/NO-RESULT and its original readiness and admission refusal remain retained.

| Evidence | SHA-256 |
|---|---|
| R2 source seal | `b011e79e27452a80189ea32edade3692b886a662cec79c5c1d4da9736f9b0a45` |
| R2 readiness terminal | `f4ed0ada5cf80a6a57caf5e7aa1dd2c54d9e5e2cede84b88414ee1f68cfc95ae` |
| R2 native start | `9503d319b2af76abd044115809bb01c6fac69f9b24bc89db2905ee4f05facfe8` |
| R2 native result | `3de59c904ecb3b223c02af0b1d7f2ad3899874aeecbb04540853a844a0b450ea` |
| R2 keeper end | `1658d078db2f1d7aae547016dba17122e9dcace02c5934f4584643c5871b7e8b` |
| R2 filed verdict | `57f783e9c7903fc50932ae9020950b50b9c203dea971fc3d82f68c9a2a8c3bf3` |
| R1 prelaunch summary | `8b39d0a4e7c292adf90d42c3d8712d3267f4db266ed5fe56b0bbf19008f10f31` |
| R1 superseded filing | `57f726bf5afdb82f910f1af2656af4974897e52bb922003a38db1d8858e39466` |
| Experimental build identity | `57ba9edfd7ecc4c6544b25b864941974ca0b190c4b77be22e66c70719879e6ee` |
| Experimental build manifest | `a956e830d0d1b4ba5743c8526bab2a5d0e94071d555c3dc4455b9332df97f9b1` |
| R2 native grant | `5f6a0de679c164a75600c860e825f4dd1c2bb0da92190a425a80fca33b0fe4b4` |

Next: campaign owner closes the eight-case recurrence task from the filed result.

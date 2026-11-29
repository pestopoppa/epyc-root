# Exact C22 RF7 PREC0 full operator result

**FAIL_CLOSED.** Same-image OFF and RF1 each passed all 102 frozen operator occurrences. RF7 PREC0 passed 94/102 and returned eight finite NMSE disagreements above the unchanged 0.0005 limit. All 102 occurrences, including the expected duplicate, 15 registered C22 targets and eight historical failure labels, were present in each arm. No occurrence was skipped, missing, unparsed or unexpectedly duplicated. The separate 32K width-eight readiness check passed 1/1.

All eight failing headers also failed in the independently filed full PREC2 matrix. The largest absolute difference between reported NMSE values for the same header was 0.000000391. All eight historical failure labels are outside this failing set. They passed the earlier independent PREC0 singleton triples, where every selected case uses filtered index zero. Matching historical input bytes are unavailable. The full PREC0 result, full PREC2 result and singleton PREC0 result each retain their own scope.

| Q heads | KV heads | Padded KV | Query width | Masked tail | PREC0 NMSE | PREC2 NMSE |
|---:|---:|---:|---:|---:|---:|---:|
| 24 | 4 | 1024 | 5 | 0 | 0.000724165 | 0.000724022 |
| 24 | 4 | 1024 | 8 | 0 | 0.001034222 | 0.001034085 |
| 16 | 2 | 1024 | 2 | 0 | 0.000580742 | 0.000580523 |
| 16 | 2 | 1024 | 5 | 0 | 0.000663304 | 0.000663085 |
| 16 | 2 | 1024 | 8 | 0 | 0.001015433 | 0.001015466 |
| 24 | 2 | 1024 | 5 | 0 | 0.000864709 | 0.000864425 |
| 24 | 4 | 768 | 3 | 17 | 0.001810895 | 0.001810639 |
| 24 | 4 | 768 | 1 | 17 | 0.001273978 | 0.001274369 |

The listed cases all use F32 Q, Q8_0 K/V, F16 causal masks, head dimension 256 and one sequence. The two full runs use the frozen suite seed 42 and exact selector on experimental source `5333392c0ea712a8160ecbfd4bb2e8520ac71227` above exact C22 `ce6fcbbde1ee58f165283fbfe74910f47bb2efba`. The bulk route markers establish treatment dispatch within each process. The retained console cannot establish the exact route for individual cases or isolate the source of disagreement without per-stage values.

The ordinary keeper held exclusive MI210 and NUMA3 primary CPUs 88–95 plus siblings 184–191. All three operators inherited 184–191. The sealed verifier checked exact argv and route settings, executable and mapped GGML, HIP and ROCr inodes, bound-device residency, process birth and two spaced KFD-empty observations after each arm. The native run started at 17:47:24 UTC and the keeper filed complete rc 0 at 17:50:47 UTC on 2026-11-29. The treatment process's numerical return was rc 1. All captured processes were absent at handback, KFD was empty, and the grant was removed. The current UTC GPU smoke family is exhausted at three ordinary admissions.

| Evidence | SHA-256 |
|---|---|
| Full PREC0 source seal | `74c9441851f070623a41707ecb05265ba9a4b0001fba44eaaba185b5f0c64459` |
| Full PREC0 32K readiness terminal | `6c1fddff20a145e31e066dbb401a1c9ab4fb107994750f9126eb417005c9914a` |
| Full PREC0 native start | `358f0e06379bf6337a88d30aeb339308bf16383f2b906c3cacb5577d1c97f6a1` |
| Full PREC0 native result | `dda86014f22e3b8258329528ffe9cbec706fe4cb64edb13841c34b3ce574689e` |
| Full PREC0 keeper end | `c31d702022679687624d1e8dd6691137c3b7f281240089b564834e4d96b26f36` |
| Full PREC0 filed verdict | `8b655086572bc129e267a51f7a789de3d0218040a7b2109357fb929510f26edb` |
| Full PREC0 numerical disposition | `10cf45dd048a984e671f706b5b143703e21e3be4366970acb4128b1df944a29a` |
| Full PREC2 native result | `f6e2239ba71a0315df9f5c0d093e5db669e5f503c8ffd80506339604d1d4cb95` |
| PREC0 singleton native result | `3de59c904ecb3b223c02af0b1d7f2ad3899874aeecbb04540853a844a0b450ea` |
| Experimental build identity | `57ba9edfd7ecc4c6544b25b864941974ca0b190c4b77be22e66c70719879e6ee` |
| Experimental build manifest | `a956e830d0d1b4ba5743c8526bab2a5d0e94071d555c3dc4455b9332df97f9b1` |
| Full PREC0 native grant | `9415db0f2e78bd19bd864b3222a2378d79a11454cd0505b0d604b4d26721ba70` |
| Full PREC0 OFF unit and raw output | `c2ad8a9bc55fb6f5b131963425736742cb90ea249b7870ac1b651c34c98f12e4` / `d7f90905782a78ba13e1b31e6faa994fcbe990dacefa916c1455d28b54d138c1` |
| Full PREC0 RF1 unit and raw output | `23a5ee6388220c12c58daabb8c00586e415eaa1f6cc3e16d44c3a16d0eee146d` / `c78c0555a51e6f9fffd71865a74d1d23f5c4dd6353c0acf7cac50b81b93411c0` |
| Full PREC0 PREC0 unit and raw output | `bf9eb5b786552ef7465318b76743134b51068aea92877b866eb2025a1c5c5583` / `457583fb88a10f1688f289baa2b49fcf90a88e0466c5c8e93f617ab5e3830c35` |

The original 0.0005 oracle remains the decision rule. No performance test or fold was performed.

Next: campaign owner closes the full PREC0 correctness task from the filed failure.

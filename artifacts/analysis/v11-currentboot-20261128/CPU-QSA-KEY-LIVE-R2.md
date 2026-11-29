# C22 CPU QSA committed-key reuse

**R2 PASS for the synthetic live-context correctness regression, 2026-11-29.** The private Qwen4exp target exercised the actual context, indexer KV allocation, recurrent suffix trim, CPU graph and persistent F32 key slab. The opt-in matched stock post-RoPE bytes and requested logits. It also matched ordered top-k tie indices through the shared scoring path for both bias branches. The tests covered consecutive prompt slices, a no-logits intermediate slice, partial-block growth, ordinary decode, a five-row chain, rejection and reuse of a physical cell with the same token and position, retained-prefix reuse, clear, partial-only restore, shift, explicit CPU policy change and an abort after an actual slab write. The regression used synthetic model weights and one and four CPU workers.

The private server linked successfully. Eight CTest cases passed. The environment-unset case constructed the plain hybrid cache without a QSA slab and completed a stock decode. The six existing CTest cases were `test-spec-dtree-paths`, `test-spec-rng-poskey`, `test-spec-dists-trunc`, `test-mtp-draft-window`, `test-mtp-input-reset` and `test-qwen4exp-fused-rope`. The input-reset case retained its two cold-start checks. The opt-in CTest case used `LLAMA_QSA_KEY_REUSE=1`. All cases inherited the selected IQK and top-k modes.

The first attempt is unchanged. It compiled and linked and passed the six stock controls, then stopped at the first positive test's request admission. It denied the selected C22 context's default-true row-exact flag even though the selected CPU row-exact threshold is zero under the frozen environment. No candidate graph ran in that attempt. R2 preserves the existing policy, admits its stable state and invalidates the epoch on an explicit change. No default or recipe was changed to make the test pass.

The synthetic tests invoke the exact private API used by the server. They leave HTTP task scheduling, real 2,048-token prompt views, normal serving trim paths, real-model stream identity, quality and throughput pending. These results carry no serving speed, accepted-work or deployment claim.

## Content binding

Parent `5b1b1b733334e7ec703672b38d0ee085cd6f21b0`, tree `678fed8be18f36612512516cd2194dd20626e4a2`. The control archive contains the unmodified parent. The private R2 patch changes 17 paths and has SHA-256 `e13ae1e8486a0b441d60a7957846f2b33fc99a8e902d07f1685f5b252d3f5a1e`. The private build version reported `10751 (qsa-e13ae1e8486a)`. The selected C22 identity receipt is `206eb947c176081d003022497ed3665b97c93b36a0d538509a32c220f4e0e1b4` and its stock binary manifest is `faea1aba52838520f37d10952468cf2168744d655aeb9561c58c6eb437c81e59`. The exact parent archive is `f88390bf6a5821576f6d5d00c0100a65caae4504c05218590622e7ca4b8c92d3`.

Both source configurations use GCC/G++ 15.2, Unix Makefiles, Release `-O3 -DNDEBUG`, native CPU and OpenMP, shared libraries, LLAMAFILE and IQK Q8_0 prefill with threshold 32. BLAS, dynamic backend loading, CPU profiling, HIP, CUDA and LTO are OFF. Normalized compiler commands were identical for the CPU dispatch, tinyBLAS, target context, model graph and server translation units. The candidate loaded its own GGML libraries, and its server and traveling test linkage and MTP packer and QSA symbols were verified.

| Private artifact | SHA-256 |
|---|---|
| `llama-server` | `68e5ec4f1ac6a61161531ca2cfcc045da884a7ff1064d1fbbc774a927e0341a1` |
| `libllama-server-impl.so` | `665b50375034b4178580f5098200927e92fcbac08219c08bded9a96c40179de3` |
| `libllama.so.0.0.10751` | `493dc1565fcac787b1dd5dec742e7971fdb58d624b8120254010230e000b739f` |
| `libllama-common.so.0.0.10751` | `af43f080ca47dd37c96789988e58a976099ce1bffe39a8c91d1ffd77f57acea3` |
| `libggml.so.0.16.0` | `0ef1f53e033e8493d5e572cd38c63d9c3e610fa4c29c4da4e5f700615a50c980` |
| `libggml-base.so.0.16.0` | `a87e896ff569d20b538ed4521948273bdcb354cfea7c349dceb5461de462ff2d` |
| `libggml-cpu.so.0.16.0` | `7cafa501d43a31f318cf29e51d34549cbd1d002d15f8f705e0a25543cd5d9822` |
| `libmtmd.so.0.0.10751` | `f23ba21e424ec8af598ba08e8b49b0a15f65975ebf8030eb65b53e40266ba0cb` |

| Metadata receipt | SHA-256 |
|---|---|
| R1 terminal | `5f02dac329dce9d199bf86f6130b9944b0c3f3f66fca0f9018db80405960b5b5` |
| R1 CTest stop | `3d167669a9e617d6f3c28e4850a02e300f7ef54dbfad70cddacb70961ad3ad27` |
| R2 terminal | `d1218b6bb1f9692031b1fd5df699e5f81e26c2519b2cc33e69bbc465c03068d2` |
| R2 grant and affinity | `f8e8e6573e22664a2ce930887d812b7587b57183a2e4a796134d47ce6f2b10e9` |
| R2 release | `724ba8b1f8b5fd22655ed12669e5494df9bb5cd21d2d06bc4b548f742300a798` |
| R2 archive and configure binding | `875d0a70e11653aeb6fb1a015d29a3a1529f40462182a91aef73b8a1f542050d` |
| R2 normalized compiler commands | `ef1c3df1b6d365c2cc06d5961f09917481881a7cf5423d830924e951057b2528` |
| R2 runtime environment bindings | `e1d270bb1f51e19e03c85ff555b56e8040eac406c3c4bd109d8b0405727d6114` |
| R2 binary digest inventory | `022c9f19324854b4238d79c77e122150b54dffaad70f8bb666680cd765f97fca` |
| R2 server linkage | `360492d8aab427eea77a261f2d92af0e5ebe79d79bc3d357dfe1b77a3e227d5b` |
| R2 unset-default test | `fa7fe82e3314b68b7a59f9c2593035061b1a410458b3065da861ac950b8eb39f` |
| R2 six stock tests | `ae89fa229fa0cbc1e1bce7d83c89aff6f3f370344283d5d5de5458cd31578705` |
| R2 opt-in test | `67b246fb23a4fd20ddaca9c445911794c60a886375926fedd28c5a37fa24988f` |
| R2 per-file source binding | `8a3050c8fb8b1932072057a1cfaeec5b8734f981aaf8ffc74a043803824c1fc9` |

Both build attempts held ordinary q2 grants and executed only on CPUs 56–59 with four build jobs and scoped GPU denial. R1 retired all descendants at 11:12:58.122 UTC on grant `build-codex-qsa-key-live-20261129T111036Z-4b19cf`. R2 retired all descendants at 11:17:54.600 UTC on grant `build-codex-qsa-key-live-20261129T111533Z-d9c5e2`. Each owning session released its grant after retirement. Peak sampled owned RSS was 2,573,332,480 bytes in R1 and 2,567,057,408 bytes in R2. Runtime output, model data, tokens, kernel source, private paths and executables are excluded from this summary.

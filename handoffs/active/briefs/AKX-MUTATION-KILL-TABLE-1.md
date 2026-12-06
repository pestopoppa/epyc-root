---
schema: epyc.brief.v1
id: AKX-MUTATION-KILL-TABLE-1
box_text_sha: t:a7330b776315b62a
author: intake
written: '2026-12-06'
accepted: auto
where:
- epyc-inference-research:scripts/kernel_rnd/autokernel
approach: 'A mutation study of a public kernel benchmark found its checker missed about one in six witnessed faults, mostly
  precision faults, because loose tolerances pass near-zero outputs on large reductions. The lane proved boundary and race
  seeds only. Bit-identity gates are immune; the numeric tiers (NMSE, KLD) are where a vacuous pass can hide. Uses the existing
  gate runner on the existing case set. A second mutation study found that more random draws barely help (179 faults caught
  with 32 draws against 177 with 5) while structured value schedules catch far more (289 and 309), so survivors get structured
  witnesses, not more random cases. Run the table once before and once after AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1 lands,
  so it shows what the new canaries add; the result also tells the AutoKernel rescope discussion how much the retained gate
  catches.

  '
acceptance: 'a JSON receipt lists each mutant, its family and killed yes/no with the killing case on both devices, every survivor
  of the gate has a recorded witness-search result and is either killed by a new canary added in the same change or listed
  as unresolved (never as equivalent), and a test shows an all-zeros and a constant output fail the numeric-tier check on
  the longest-KV softmax or attention case. Stop rule: model none (op-level) · build Super-Champion 97163a1a5 · metric mutants
  killed / planted per family · question: which fault families can pass the keep gate today · effect vs error: deterministic
  · checkpoints: 10 HIP mutants, then 10 AVX-512 · stop on answer: 10 of 10 killed on a device closes that device with no
  new canary · futility: none'
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-inference-research:scripts/kernel_rnd/autokernel: tree:938cb90acc3fadf024e9f297e68e5b61dc59cdd7
---

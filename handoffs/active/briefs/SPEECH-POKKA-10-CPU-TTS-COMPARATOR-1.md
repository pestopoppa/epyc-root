---
schema: epyc.brief.v1
id: SPEECH-POKKA-10-CPU-TTS-COMPARATOR-1
box_text_sha: t:2797cdbc5cbf4b85
author: intake
written: '2026-12-25'
accepted: owner
where:
- epyc-inference-research:scripts/benchmark/answer_scoring.py@478a77892
- epyc-root:handoffs/active/speech-and-multimodal.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w0q.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w1l.md
approach: '1) Install Pokka 1.0 Q8 in an isolated venv/scratch environment, verify explicit backend=''cpu'' execution and
  voice-preset attribution hygiene, and confirm zero GPU interaction (HIP_VISIBLE_DEVICES=-1). 2) Run matched CS-4 EN and
  IT exact-value prompts on EPYC 9655 spare/bench CPU band alongside qwentts.cpp, recording separate SSE-text latency, first-PCM
  TTFA, RTF, RSS memory, and ASR-verified exact-value WER. 3) Emit a clean comparator receipt verifying true CPU TTFA (distinct
  from Apple M4 Pro Metal 35.5 ms) and recommending keep/park.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_pokka10_cpu_tts_comparator.py
new_tests:
- tests/test_pokka10_cpu_tts_comparator.py
non_goals:
- Do not claim Apple Metal 35.5 ms TTFA on EPYC CPU (corrected in K5) or interrupt active S1/S2 kernel sprint runs.
tier: luna
grounded:
  at: '2026-12-25'
  blobs:
    epyc-inference-research:scripts/benchmark/answer_scoring.py@478a77892: bb1e0fe958e16a945df56dc373cdfa7dfb1a1f90
    epyc-root:handoffs/active/speech-and-multimodal.md: 982e2d4da6257d3e286c780ece4df13604794aaf
    epyc-root:research/deep-dives/intake-20261225-dec25/w0q.md: 902284e025b89ceae66abeb17daaa6205ffbddcc
    epyc-root:research/deep-dives/intake-20261225-dec25/w1l.md: 9851ed59cd07e1e33e00ed19074d6ccdbb073cc2
---

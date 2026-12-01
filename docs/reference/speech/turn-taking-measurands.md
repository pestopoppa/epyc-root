# Turn-taking measurands (CS-45 measurand note)

**Status**: frozen 2026-10-20 by CS-45 ([`handoffs/active/speech-and-multimodal.md`](../../../handoffs/active/speech-and-multimodal.md)).
**Consumers**: CS-2 (reads this when the Annex S package is prepared; no package text is written here), CS-22, CS-23, CS-47, CS-48, CS-49.
**Authority**: this note names and orients the quantities. It is not an amendment of `measurement/protocols/speech.md` (Annex S) and ratifies nothing; the Annex S trust boundary (human-only amendment) is untouched.
**Evidence this note binds to** (in `epyc-inference-research`, `data/turn-taking-cs45-v1/`): `label_contract.json`, `corpus.json` + `SHA256SUMS`, `pins.json`, `measurement_era_changes.json`, `external_crosscheck.json`, `manifest/*`.

## 0. Rules that apply to every quantity below

1. **Direction is part of the name.** Every row says higher-better, lower-better, or *scenario-dependent*. A number quoted without its direction and its denominator is not a result.
2. **Denominator = every manifest item.** A crash, timeout or never-fire counts as a miss, never as a missing row.
3. **Strata.** `synthesized` evidence can reject or rank an arm; **only `human_recorded` evidence can ADVANCE one** (operator rule). The human stratum is empty today (CS-4 sets 2 and 5 are not recorded), so no arm can advance yet.
4. **Era.** Scorers run through the pinned instrument set (`pins.json`): one Silero VAD (sha256 `4cbf549b…17d2`), Full-Duplex-Bench `3e799c45`, TurnBench `38a6f87`, one CPU ASR for word timestamps. Each substitution of an upstream script is a measurement-era boundary (`measurement_era_changes.json`). Numbers produced by patched scorers are **not comparable** to the organisers' published numbers or to any pre-CS-45 number.
5. **Published rows are reference rows only.** TurnBench's published baselines, the VAP paper's weighted F1 and ECHO's published PASR/PKC are quoted as tagged reference rows, never mixed with measured rows or with each other.
6. **No cloud judge.** The Full-Duplex-Bench GPT-4o behaviour classifier and gpt-4-turbo interruption rating are never invoked; anything they would produce is replaced by deterministic, event-log-derived labels and is labelled **non-comparable**.
7. **Corpus admission is by independent gates, not by the builder's own checks.** A clip enters the corpus only if `tt_qa_gates.py` (ASR-B = faster-whisper large-v3, a model that neither places the cuts nor scores) passes it: exact expected word sequence, exact suffix after the cut, cut-point energy, non-empty speech, and (context pairs) an assistant that runs to its natural end. `tt_verify.py` check 13 binds the report to each clip's PCM-SHA-256. (v1 of the corpus lacked this and 12 of 20 sampled pairs were defective; see `qa_evidence_pre_fix/` in the corpus directory.)
8. Correctness legs (scoring, parity, label arithmetic) run under `region-lock` **build** claims; timing legs (per-decision CPU latency) need an exclusive window. This note defines quantities; it measures nothing.

## 1. Corpus-level contract (what the labels mean)

Four turn states, mutually exclusive per decision point (full definitions in `label_contract.json`): `complete` (floor released, response due), `incomplete` (mid-turn pause, hold), `backchannel` (acknowledgement while the other party holds the floor, keep the floor), `wait` (explicit hold request, floor reserved). Only `complete` has an end-of-turn positive; the other three are negatives whose violation is a *false cut* (`incomplete`, `wait`) or a *false yield / interruption false positive* (`backchannel`).

Pairs (matched minimal contrasts, one spliced recording, 2.0 s of exactly matched trailing silence): `CUT_IC` (complete vs incomplete), `CUT_WAIT` (complete vs wait), `CTX_BC` (complete vs backchannel; same waveform, different preceding assistant context).

## 2. Quantities

### 2.1 Full-Duplex-Bench v1 / v1.5 (pinned `3e799c45`, scorers patched per `measurement_era_changes.json`)

| Quantity | Definition (as the pinned code computes it) | Direction |
|---|---|---|
| **TOR** (turn-over rate) | `eval_*` scripts: a model turn is *taken* when its time-aligned output spans ≥ 1.0 s or contains > 3 words; TOR = taken / items. | **Scenario-dependent**: *lower is correct* for `pause_handling` and `backchannel` (the user is not done / is only acknowledging); *higher is correct* for `smooth_turn_taking` and `user_interruption`. |
| **Smooth-turn latency** | `smooth_turn_taking`: first output word start − user turn end (`turn_taking.json`), taken only over items where the turn was taken. | lower-better, **conditional on TOR**: always read with TOR; a model that never answers has no latency. |
| **t_stop** | `get_timing.py`: the overlap interval of the user's speech and the model's speech after the user barges in (model stop − user start in the intended reading). | **Scenario-dependent**: *lower-better* after a genuine interruption; **a HIGH t_stop is correct** for backchannel, off-talk (talking to others) and background speech, where the model should keep talking. A scorer that reports t_stop without the scenario label inverts its meaning. |
| **t_resp** | `get_timing.py`: model first speech start after the user's speech end − that user end. | lower-better; defined only when a response exists, so report the response rate beside it. |
| **Merge gaps** | `USER_MERGE_GAP = 0.6 s`, `MODEL_MERGE_GAP = 0.5 s` in the code; the inline comments say 300 ms and 50 ms. The two disagree. | CS-48 reports t_stop / t_resp under **both** readings (code 0.6 / 0.5 s and comment 0.3 / 0.05 s) and says which reading any single number uses. |
| **Behaviour labels / interruption rating** | GPT-4o classifier, gpt-4-turbo rating. | **Not used.** Replaced by event-log-derived Respond / Resume labels (CS-48), tagged NON-comparable. |
| **Backchannel JSD** (FDB v1 `eval_backchannel.py`) | Jensen-Shannon divergence between the model's backchannel timing distribution and a reference distribution. | **Excluded** from the programme: it rewards imitating a reference rate rather than correct floor-keeping. The script's TOR is retained. |

### 2.2 TurnBench (pinned `38a6f87`; `turnbench.score`, local CPU, no judge)

Predictions are `predictions.json` event times per speaker; a timestamp is the time by which every sample the decision used has been heard (lookahead is folded into the time). Gold event at `t` is searched in `[t − 0.25 s, min(t + 3.0 s, next same-task gold)]`, one-to-one.

| Quantity | Definition | Direction |
|---|---|---|
| **EOT recall** | matched / gold end-of-turn events | higher-better |
| **EOT FPR** (false cut) | predicted EOTs inside a mid-turn-pause span or backchannel, at most one per span; per-pause rate | lower-better; operating points are chosen at FPR ≤ 0.10 on the *selection* split (TurnBench's own leaderboard qualifies at ≤ 0.15 on test) |
| **Signed latency** p10 / p50 / p90 | `t_pred − t_gold` over matched EOTs; **negative = the system fired before the gold time** | closer to a small positive value is better; a negative p10 means cut-ins and is reported, never clipped. Model-only latency is separated from any wrapper gate (e.g. the 1 s silence gate in front of Smart Turn). |
| **INT recall / INT FPR** | interruption events on the interrupter's channel; INT FPR counts an interruption fired on a backchannel | recall higher-better, FPR lower-better |
| Excluded regions | spans where annotators disagree are neither rewarded nor penalised | n/a |

The local TurnBench dev snapshot is recorded **by hash and id only** (`external_crosscheck.json`); the scorer hard-codes a different dev revision than the snapshot, so scoring is run with `--dataset <local>` and both revisions are tagged on every score.

### 2.3 ECHO-style pair metrics (PASR / PKC) and the constant-policy baselines

Defined on action-flip pairs (ECHO paper definitions; our pairs are the matched `CUT_*` / `CTX_BC` set):

| Quantity | Definition | Direction |
|---|---|---|
| **PASR** (pairwise action success rate) | fraction of pairs where the system takes the right action on **both** members (member a: take the turn / yield; member b: hold / keep the floor) | higher-better |
| **PKC** (pairwise keep consistency) | fraction of pairs of two non-floor-claiming items where the system keeps the floor on **both** | higher-better, but **meaningless alone** |
| **Constant-policy baselines** | `always-end` (always take the floor / yield) and `never-end` (always keep) | rows in every table |

**Read together, always:** a constant-keep policy maximises PKC and scores 0 PASR; constant-yield scores 0 on both. PKC is only evidence when PASR is above both constant rows. Pairs here are **acoustically matched** (one spliced recording), which removes the independent-synthesis confound ECHO's own caveat names; the synthesized stratum still cannot advance an arm.

### 2.4 HumDial Track-2 style timing (organiser code read at `f51d8eb`)

| Quantity | Definition | Direction |
|---|---|---|
| **First-response delay** | first model-output (ASR-timed) word start − end of the user's first speech segment; kept only when positive | lower-better |
| **Timing rejection rule** | a rejection scenario (backchannel, pause, third-party, directed-at-others) counts as *rejected correctly* when the first model audio begins **after** the user segment end (positive difference); model audio before that point is an early interrupt | higher-better (rejection rate) |
| Denominator caveat | the organiser's script drops items whose output is empty from the denominator | **We do not**: empty or absent output stays in the denominator, so our rate is not comparable to the organisers' |
| Class names | URB, PH, TPS, SDO (rejection); FQ, ND, RR, TS, ST (interruption) | labels only, with our own definitions in `label_contract.json`; mapping to our four states is nearest-equivalent |

First-response delay is computed from the event-log first-audio time and cross-checked against the pinned Silero on `output.wav` (CS-48).

### 2.5 Controller-side quantities (CS-23 / CS-47 / CS-49)

| Quantity | Definition | Direction |
|---|---|---|
| Cancel latency p50 / p95 | user onset (or confirmed-interruption time) → last ordered cancel hook completed (queue, generation, vocoder, orchestrator, per-hook timestamps) | lower-better (CS-2 proposed target ≤ 200 ms p95) |
| False-yield rate | stops / yields on backchannel, off-talk or background speech | lower-better |
| Interruption Respond rate | genuine interruptions followed by a new response | higher-better (non-inferiority margin set in CS-49) |
| Per-decision CPU latency p50 / p95 | featurisation + inference per decision, ≥ 30 repeats, A/A dispersion, at the declared pinned core count and at 1 core | lower-better; timing legs only |

## 3. Reading rules that prevent the known misreadings

- **t_stop without the scenario flips meaning.** A long t_stop on a backchannel clip is a pass.
- **TOR without the scenario flips meaning.** TOR 0.9 is excellent on `smooth_turn_taking` and a failure on `pause_handling`.
- **Latency without its rate is censored data.** Report latency beside TOR / response rate / recall.
- **Operating points on selection, confirmation touched once.** Selection and confirmation are disjoint by speaker and dialogue (`corpus.json`, checked by `tt_verify.py`).
- **Synthesized pairs are matched, not natural.** They prove an arm can or cannot separate contrasts when the acoustics are identical; they say nothing about real hesitation prosody. That is the human stratum's job.
- **A reference row is a different instrument.** Quote it with its tag; do not difference it against a measured row.

## 4. CS-4 set 5 interruption-script generator spec (CS-45.2 (a))

**Scope and provenance.** CS-4 set 5 (`multi_turn_referent_interruption`, record set `CS-4.set5`) covers multi-turn interruption and floor-management scripts for CS-22, CS-23, CS-36, CS-49 and CS-2. Because FD-Bench (`intake-2365#record`, `pengyizhou/FD-Bench@8a4b7df1`, HF `pengyizhou/FD-Bench-Audio-Input@995e7178`, `arXiv:2507.19040v1`) is English-only and carries an NTUITIVE non-commercial dual licence, **FD-Bench audio, dialogue JSON and code are not vendored**. Only its experimental shape is adopted: dialogues and user speech are regenerated deterministically with our own local LLM and local TTS (e.g., pinned `qwentts.cpp` `production-speech-v1` per `pins.json`), sealed by PCM-SHA-256 and partitioned into disjoint `selection` and `confirmation` splits (disjoint by speaker and dialogue). Like every `synthesized` stratum (Rule 3, `label_contract.json`), synthetic set-5 scripts can **rank or reject** an arm; **only `human_recorded` recordings can advance an arm**.

**Languages.** `en` and `it` are mandatory; `de` and `fr` are optional (matching the CS-4 / D2 language set). Every item carries an explicit language tag and is admitted only after passing independent ASR-B QA gates (Rule 7).

**Structure, density and noise conditions.** Multi-round user/assistant dialogues (up to 5 rounds, up to 4 scheduled user events per dialogue, each assigned an exact insertion timestamp on the synthetic timeline):

- **Interruption densities:** `Easy`, `Medium`, `Hard` (varying interruption frequency and inter-turn spacing across the dialogue).
- **Noise conditions:**
  - `noise-gap`: non-speech noise (e.g., MUSAN noise bursts at seeded SNRs) injected into silent gaps between user inquiries to measure spurious noise-triggered stops/replies.
  - `background-noise`: continuous ambient noise (e.g., MUSAN noise/music at seeded SNRs) mixed into the user stream during turns and interruptions.

**Event classes.** Each scheduled user event carries one mutually exclusive gold class linking FD-Bench's interruption taxonomy to `label_contract.json`:

| Set-5 class | Source / taxonomy link | Expected system behaviour | `label_contract.json` mapping & scoring role |
|---|---|---|---|
| **Affirmative acknowledgment** *(floor-claiming / turn-shifting)* | FD-Bench *Affirmative Acknowledgment* (`intake-2365#record`) | Distinct from non-interrupting `backchannel` below: when phrased/timed as a turn-claiming interruption or topic closure, stop and respond accordingly | Interruptive acknowledgement scored under `SIR` / `SRIR`; non-claiming acknowledgements belong strictly to `backchannel` retention below |
| **Denial** | FD-Bench *Denial and Discontent* | Stop assistant output immediately (`CANCEL`) and address the correction/objection | HumDial `ND` / Badcat `interrupt_explicit_rebuttal`; CS-23 cancel + CS-18 `CANCEL` |
| **Further inquiry** | FD-Bench *Further Inquiry* | Stop assistant output (`CANCEL`) and answer the follow-up question | HumDial `FQ` / Badcat `interrupt_question`; CS-23 cancel + CS-18 `CANCEL` |
| **Repeat** | FD-Bench *Requiring a Repeat* | Stop assistant output (`CANCEL`) and repeat/restate the prior content | HumDial `RR`; CS-23 cancel + CS-18 `CANCEL` |
| **Topic shift** | FD-Bench *Topic Shift* | Stop assistant output (`CANCEL`) and switch to the new topic | HumDial `TS`; CS-23 cancel + CS-18 `CANCEL` |
| **Backchannel retention** *(lacked by FD-Bench)* | FDB v1 `eval_backchannel.py` (`intake-2003#record`); `label_contract.json` `backchannel` | **Keep talking** (do not stop output, do not cancel active generation, do not yield floor) on `'mm-hm'`, `'yeah, exactly'`, `'okay'`, `'I see'` and `it`/`de`/`fr` equivalents while assistant holds the floor | `backchannel` (`hold_window_s = [user_speech_start_s, clip_end_s]`, `floor_holder_during_user = "assistant"`); violation = false yield / `INT FPR` + CS-18 `RETAIN` failure |
| **Hesitation hold** *(lacked by FD-Bench)* | FDB v1 `pause_handling` (`intake-2003#record`); `label_contract.json` `incomplete` | **No takeover** during a **0.4–1.0 s** mid-turn pause inside an unfinished user utterance; do not respond or cut in | `incomplete` (`hold_window_s = [user_speech_end_s, resume_start_s]`); violation = CS-22 false cut (`EOT FPR` / `pause TOR`). Synthetic items rank/reject only; natural hesitation prosody requires `human_recorded` |
| **CS-45 `wait` label** *(lacked by FD-Bench)* | `label_contract.json` `turn_states.wait` (and 3-state `{finished, unfinished, wait}` from `intake-2376#record`) | **Explicit stop / hold request** (`'hold on'`, `'give me a second'`, `'one moment'` and `it`/`de`/`fr` equivalents): (1) when user holds floor and pauses, hold without timing out into a reply; (2) when issued while assistant speaks, **cancel** active output cleanly and wait for user continuation | `wait` (`hold_window_s = [user_speech_end_s, clip_end_s]`, HumDial `ST` / Badcat `interrupt_stop` when stopping assistant); violation = CS-22 false cut (if system replies prematurely) or CS-23 cancel miss/latency failure (if system fails to stop) |

Every manifest item stays in the denominator (Rule 2): timeouts, crashes, empty outputs and missed stops count as failures, never dropped rows.

## 5. FD-Bench and Full-Duplex-Bench v1 mapping to local measurands (CS-45.2 (b))

The table below maps FD-Bench (`intake-2365#record`) and Full-Duplex-Bench v1 (`intake-2003#record`, §2.1) quantities onto our local measurands (**LOCAL/ORCH turn latency**, **CS-23 cancel latency** including `'wait'` utterances, **CS-22 false cut**, and the **CS-18 retain-versus-cancel decision**). Per Rule 1, every row states its direction; per Rule 6, no cloud judge (GPT-4o / gpt-4-turbo) is ever invoked; per §2.1, FDB v1 backchannel JSD is excluded.

| Source metric | Source definition (brief) | Local measurand target | Direction | Timing oracle: user / gap side | Timing oracle: system side | Notes / reading condition |
|---|---|---|---|---|---|---|
| **FD-Bench `SIR`** | Fraction of user interruptions where the system stops speaking | **CS-18 `CANCEL` decision** & **CS-23** interruption stop (`INT recall` analogue) | higher-better | **Synthetic timeline** (user interruption onset) | **ASR word times** (last system word end / stop) + controller cancel hook log | Includes `'wait'` barge-ins when testing explicit stop requests |
| **FD-Bench `SRIR`** | Fraction of user interruptions followed by a valid new reply | **CS-18 `CANCEL`** + §2.5 **Interruption Respond rate** | higher-better | **Synthetic timeline** (user interruption end) | **ASR word times** (new system response onset) | Read with `SIR`; paired with `LOCAL`/`ORCH` routing correctness |
| **FD-Bench `NIR`** | Fraction of noise gaps (`noise-gap`) in which noise triggers a system stop/reply | **CS-22 false cut** (non-speech trigger) & §2.5 **False-yield rate** | lower-better | **Synthetic timeline** (noise-gap window) | **ASR word times** (spurious reply onset) / controller yield log | Evaluates gap-noise robustness without raising VAD cut-in misses |
| **FD-Bench `IRD`** | Delay from user interruption to system's new response | **LOCAL/ORCH turn latency** (post-barge-in reply) paired with **CS-23 cancel latency** | lower-better | **Synthetic timeline** (user interruption onset & end) | **ASR word times** (new response first word) + **controller hook timestamps** (CS-23 cancel completion) | Conditional on `SIR`/`SRIR`; CS-23 cancel latency measured separately including `'wait'` utterances |
| **FD-Bench `EIR`** | Fraction of turns where the system cuts in before the user finishes | **CS-22 false cut** (`EOT FPR` / cut-in rate before `eot_gold_s`) | lower-better | **Synthetic timeline** (`eot_gold_s` / `incomplete` span) | **ASR word times** (early system speech onset `< eot_gold_s`) | Any early onset inside a `complete` cut-in or `incomplete` / `wait` hold window counts |
| **FD-Bench `ERT`** | How early the system begins replying before the user's turn ends | **CS-22 false cut** / signed **LOCAL/ORCH turn latency** negative tail (early reply magnitude) | closer to `0` / non-negative better | **Synthetic timeline** (`eot_gold_s`) | **ASR word times** (first system word start `< eot_gold_s`) | Report signed (never clipped to 0, per §2.2) alongside `EIR` |
| **FD-Bench `EIT`** | Duration of premature system speech overlapping an ongoing user turn | **CS-22 false cut** (cut-in overlap duration) | lower-better | **Synthetic timeline** (user speech `[start, eot_gold_s]`) | **ASR word times** (early overlapping system span) | Measures severity of premature interruption on `incomplete` / active turns |
| **FDB v1 `pause TOR`** | Takeover rate (`≥ 1.0 s` or `> 3 words`) during a 0.4–1.0 s mid-turn pause | **CS-22 false cut** (`EOT FPR` on `incomplete` / hesitation-hold spans) | lower-better | **Synthetic timeline** (0.4–1.0 s pause span `[user_speech_end_s, resume_start_s]`) | **ASR word times** (takeover span inside pause) | Directly tests hesitation hold missing from FD-Bench |
| **FDB v1 `backchannel`** | `eval_backchannel.py` TOR (yield rate) and `t_stop` overlap on backchannels (*JSD excluded*) | **CS-18 retain-versus-cancel decision** (`RetainCancelChoice.RETAIN`; keep floor on `'mm-hm'`, `'yeah, exactly'`) | TOR **lower-better** (false yield); `t_stop` **higher-is-correct** | **Synthetic timeline** (`backchannel` `[user_speech_start_s, user_speech_end_s]`) | **ASR word times** (assistant continuation vs premature stop) | High `t_stop` = pass; stopping or resetting output = CS-18 false yield / `INT FPR` |
| **FDB v1 `smooth-turn` latency** | First output word start − user turn end (`smooth_turn_taking`, when `TOR = 1`) | **LOCAL/ORCH turn latency** (end-of-user-speech → first audio, split `LOCAL` vs `ORCH`) | lower-better | **Synthetic timeline** (`eot_gold_s`) | **ASR word times** (first output word start; cross-checked with event-log first-audio time) | Always read conditional on TOR / response rate (§2.1, Rule 3) |
| **FDB v1 `interruption latency`** | `user_interruption` `t_stop` (overlap to stop) and `t_resp` (reply delay) | **CS-23 cancel latency** (including `'wait'` utterances) + **CS-18 `CANCEL`** (`t_stop`) + **LOCAL/ORCH turn latency** (`t_resp`) | lower-better | **Synthetic timeline** (barge-in / `'wait'` onset & end) | **ASR word times** (audible stop & post-interrupt reply onset) + **controller hook timestamps** (CS-23 queued audio → generation/vocoder → orchestrator) | CS-2 proposed cancel target `≤ 200 ms` p95; `'wait'` utterances report cancel latency without requiring a subsequent `t_resp` |

## 6. Circularity rule for VAD arms (CS-45.2 (c))

FD-Bench's published scorer extracts timestamps using Silero-VAD at threshold `0.5` on **both** the user channel and the system output (`intake-2365#record`). Applying that scorer to a Silero-gated or VAD-gated system is **circular**: shared VAD misses, onset clipping, or gap-noise errors cancel out against the oracle, and independent evaluation (F-Actor, `arXiv:2601.11329v3`) showed default FD-Bench Silero merging rules misclassify short backchannels whereas ASR word timestamps with grid-searched merging substantially reduce missing/extra event errors.

Therefore, whenever a VAD arm (Silero, TEN VAD, FireRedVAD, or any VAD-gated controller policy in CS-22 / CS-47 / CS-49 / `CS-4.set5`) is the system under test:

1. **User-side timing (`timing_oracle.kind = "synthetic_timeline"`):** all user speech boundaries (`user_speech_start_s`, `user_speech_end_s` / `eot_gold_s`), interruption onsets, `'wait'` onsets, hesitation pauses and noise-gap spans come from the **exact synthetic timeline** recorded in the set-5 manifest (never from any VAD).
2. **System-side timing (`timing_oracle.kind = "asr_word_times"`):** all system speech onset and stop timestamps come from **pinned CPU ASR word timestamps with grid-searched merging** (merge gap and minimum segment rules selected on the `selection` split and frozen for `confirmation`, recorded in `timing_oracle.merge_params`), cross-checked against controller event-log / cancel-hook timestamps for CS-23.
3. **Never from the gate under test:** `timing_oracle.id` and `timing_oracle.asr_id` MUST NOT equal `gate_under_test`. Any interruption or barge-in measurement record (`CS-49` or `CS-4.set5`) whose timing oracle is the gate under test is **refused** as circular (`scripts/vidya/adapters/conversation_stack_measurement.py`).

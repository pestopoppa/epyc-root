# Experimental 5b1 operator decisions

Daniele attested to both decisions on November 29 at 12:49 UTC. The reviewed command verified both installed records against the frozen inputs. The archived files preserve the original bytes. [N10 receipt](../../artifacts/operator/v11-candidate-decisions-20261129/n10-c22-v6-c23-5b1-20261129.json) · [Six-family matrix receipt](../../artifacts/operator/v11-candidate-decisions-20261129/rowprefix-v11-.json)

To repeat the original procedure, run this command and type `Daniele` at the terminal to attest. Omit `--apply` for a read-only preview. Append `--only matrix` or `--only n10` to limit either mode to one decision. Run it as your normal user from any directory. The launcher verifies the Python script and runs those same bytes. The script invokes sudo only to install a root-owned receipt.

```bash
bash /workspace/.worktrees/v11-operator-bundle-20261129/scripts/operator/run_ratify_v11_candidate_decisions_20261129.sh --apply
```

- **Serving matrix.** Release exactly six reviewed Rowflow families for `5b1b1b733` with binding `43fcf2f47665`, including VL-30B CPU placement `0-47,96-143` and `interleave=0,1`. The release is written to `/mnt/raid0/llm/tmp/compute-flags/operator-ratify/rowprefix-v11-.json`. The kernel owner uses its VL override and runs the standard rehearsal and admission steps. [Six-row source audit](../../artifacts/analysis/v11-currentboot-20261128/MATRIX-43FC-SOURCE-AUDIT.md)
- **N10.** Apply the existing Annex V §V6 rule to frozen C22 N10 evidence for Q38FN and A3B. The upper paired excess-KL bounds were 0.000348 and 0.000395 nats, against a frozen 0.003-nat margin above each model’s repeat floor. Accept the operator-directed aged-boot evidence for this decision only and approve the N10 fold into exact experimental commit `5b1b1b733`. The C21 `FAIL_KLD` verdict remains recorded. The kernel owner archives and honors `/mnt/raid0/llm/tmp/compute-flags/operator-ratify/n10-c22-v6-c23-5b1-20261129.json`. [Annex V](../../measurement/protocols/divergence.md#v6-no-universal-bands--the-decision-rule) · [Frozen N10 evidence](mmid-n10-c22-20261128.md)

Each receipt is installed once. Rerunning the command recognizes matching receipts and offers to finish any pending decision. A conflicting receipt stops the command. Champion designation, production promotion, changes to the measurement protocol and reboot require their existing separate authority.

**Historical pre-R4 budget status.** The N512 transfer family has used its three countable GPU readiness attempts for November 29 UTC. If the kernel owner has a fully reviewed successor, the separate decision is to wait for the next UTC budget window or authorize one logged R6 smoke for that exact successor. The command above leaves the R6 budget and row queue outside its scope. R3 has zero scored visits and the served comparison remains unresolved. [R6 publisher gate](../../scripts/coordination/rowflow/family_strikes.py) · [N512 transfer R3](../../artifacts/analysis/v11-currentboot-20261128/perf20-screen/gpu-prefill-solution-prep/n512-transfer-r3/README.md)

The operator subsequently directed the serving comparisons. N512 completed R6 with twelve process visits, unresolved timing and no fold. The exact-row override retained the recorded family history. [Completed GPU comparisons](gpu-prefill-e2e-20261129.md)

Next: the kernel owner consumes the verified receipts at the ordinary admission boundary.

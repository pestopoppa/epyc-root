# Stable Gated DeltaNet-2: Understanding and Mitigating Recurrent State Instability

intake-3043#record · Sweep 1. [Primary source](https://arxiv.org/abs/2611.34051)

## Evidence

A symmetric erase operator and a decay-regulated residual write retain chunkwise execution. The square-root-in-length bound assumes bounded values and zero initialization. In freshly trained roughly 1.6B models the recurrent 128K RULER average rose from 4.82 to 11.62; the hybrid nine-task average rose by 0.62 points.

- The symmetric erase operator is nonexpansive under the stated assumptions. [§4.2 Proposition 4.1](https://arxiv.org/html/2611.34051v1)
- The recurrent-model RULER comparison reports 11.62 versus 4.82. [§5.2 Table 3, recurrent at 128K](https://arxiv.org/html/2611.34051v1)

## Applicability and uncertainty

The hybrid 128K result 8.78 trails beta-Guard at 10.52. Finite-prompt training variance and recurrent versus hybrid results matter. This is an architecture/training change. Long-context norm and write-suppression diagnostics can be separated from enabling any change to the production recurrence.

The recurrence changes what compatible weights expect. Both HIP wave64 and CPU SIMD could implement the new arithmetic with suitable weights. Current C22 weights provide no comparison of the trained architecture.

Read extent — §§3–5, stability proposition, evaluation tables and Appendix B.1 failure counts; no proof replication or trained checkpoint run.

## Derived actionables

**M14 · monitor**. On a compatible trained checkpoint or an observed state-growth failure, record state norm and logits by context length, precision and reset/replay mode before selecting fused or chunkwise kernels.

The new erase/write equations require compatible trained weights. State growth is a mathematical/training result, not measured local inference instability. Use the same weights and token stream, normalize state and output comparisons, and distinguish recurrent, hybrid and compute precision. CPU and GPU can both run a diagnostic reference; published RULER numbers do not select a local kernel.

Owner and inspected implementation — [autokernel-loop](../../../handoffs/active/autokernel-loop.md). GDN-FUSED-VARIANT, KPF-STATE-COPY-CENSUS; recurrent vs hybrid SSM state.

## Sources surfaced

Additional training and architectural baselines do not change the compatible-checkpoint trigger.

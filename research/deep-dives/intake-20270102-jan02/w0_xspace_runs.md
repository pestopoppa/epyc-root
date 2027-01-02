<!-- ENTRY: intake-5303 -->
## GGUF run directory

The GitHub Contents API matched the retained directory listing for the GGUF run, including the Git object IDs for its two files and two subdirectories. The listing gives the reviewer a concrete route from the run label to the checked-in evidence. The object IDs also give Wave 1 a way to confirm that the selected artifacts match this capture if the main branch advances. At directory depth the run label identifies the path. Quantization, serving configuration, and any claimed reliability result require evidence from the named artifacts.

In Wave 1, start at the metadata to identify the unit counted as a turn and the scope of any published counters. Use the sanitized model configuration to establish which model and settings the run records. Then follow the evaluation directory to the result artifacts for the score, threshold, and eligible denominator. Preserve the source field for each count so that retries, tool errors, successful calls, and compactions can be reconciled with the reported total. A single assistant turn can carry several tool calls, so turns and calls need their own denominators. An exact gate score also needs the rule that determines whether it passed.

The EPYC AutoPilot model gate report supplies a local comparison point through its journal-based tool-call aggregation. A field-level mapping should establish how each x-space count aligns with that consumer before a percentage from the checked-in run is used to interpret EPYC traces. Keep the claim at the level of the published run until that mapping is in hand.

<!-- ENTRY: intake-5304 -->
## Q3K run directory

The Q3K path resolves to its own directory listing. GitHub returned the same object IDs as the retained source for the application and evaluation subdirectories and both JSON files. The Q3K artifact references give Wave 1 a way to establish this arm's configuration and results independently. In particular, the run label alone cannot identify the precise weight file or establish which decoding controls were in use.

Build the comparison from the evaluation evidence. Record the exact Q3K gate scores, pass rule, and case population alongside the reported turns, tool calls, tool errors, and compactions. Preserve where each value was found. Then compare the evaluation case set and execution settings with the GGUF record. If the harness revision, reasoning settings, context budget, or decoding strategy differ, document the differences before interpreting a gap in tool reliability. That check determines whether a side-by-side description can support a quantization hypothesis or whether a matched EPYC replay would be needed.

The EPYC failure-forensics trajectory reader is a concrete consumer for this comparison. Its error-turn field counts at the trajectory-step level, so Wave 1 should establish whether a published tool error represents a failed call, a turn carrying an error, or a terminal failure. Compaction records offer another boundary to inspect when tracing a change in behavior across a long session. Keep those observations at their original granularity when mapping them to EPYC, since the choice of denominator can change the apparent reliability of the same run.

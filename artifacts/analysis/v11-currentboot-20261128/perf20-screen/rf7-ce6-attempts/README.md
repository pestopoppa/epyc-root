# Exact C22 RF7 correctness evidence

The final readiness passed one seeded RF7/PREC2 CPU-oracle comparison on MI210. The 102-case full matrix remains unchecked. Both native launch attempts ended before starting an operator, so OFF, RF1, and RF7 each have 102 unexecuted occurrences. The outcome is incomplete. The base C22 image remains selected.

ATTEMPTS.json records readiness and direct attempts, identities, and all unexecuted members. Missing process birth or residency fields were unavailable at the corresponding failed readiness, and are left null. Per-attempt raw outputs are gzip copies. The offline r5 affinity repair is staged but unpublished. SHA256SUMS binds every included artifact.

All source bundle files are additionally archived losslessly with decoded hashes in ARCHIVES.json. This preserves raw receipts unchanged.

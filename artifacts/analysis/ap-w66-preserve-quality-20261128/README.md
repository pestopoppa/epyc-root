# W66 preservation quality checkpoint

Both fixtures and all controls were sealed before GPU publication. The run compares original and preserved template history on Qwen3.6-35B-A3B-MTP Q8_0 with C22 on MI210, four split f16-KV slots at 131,072 tokens per slot, MTP D2 and scheduler 0/0. It has no new GPU observations.

The W66 checkpoint comes from a real repair that initially passed both tests and accepted a same-content receipt substitution. The archived successor passed both tests and rejected that substitution. The distinct held-out PFXC-A3 checkpoint contains a model-authored cache-sizing document that passed the independent V6 check. Four deterministic stock OpenCode controls proved matched input messages and tools before the changed template setting. All six archived strict-format wrapper failures reproduced offline. [Offline controls](offline-controls.json) · [Case provenance](case-provenance.json)

The source seal refers to the exact private runtime and fixtures in the verified RAID archive. This packet preserves inspection code, protocol, hashes, and offline control outcomes. The command payload shares the N10 GPU mutex through cleanup and KFD retirement. The archive retains the private worker histories, request bodies, databases, fixtures and blind assignment. The [checkpoint receipt](CHECKPOINT.json) binds the archive manifest and custody record. [Runtime protocol](protocol.json) · [Held-out rubric](pfxc-summary-rubric.md)

Next: RTG-02 publishes the first W66 pair after an approved host-health reset and the N10 GPU handoff. [Resume procedure](RESUME.md)

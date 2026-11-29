# Compact replay disposition

All 736 P1024 staging chains resolve under the frozen compact metadata, with 368 chains at width 512 and 368 at width 508. No width-4 chain contributes. This is a dispatch/geometry/clock join with no physical tensor pointer payload. The six-class totals are in EXPOSURE.json. Joined stage union is 201923903 ns, exclusive 201923185 ns. The 718 ns difference is retained in the union and never credited as exclusive savings. There is no device timing or measured optimization saving.

The original read-only reducer failed because it treated any overlap between same-queue profiler envelopes as an invalid launch order. The diagnostic found one such unpack/H20 boundary (58 ns) and two H20/GEMM boundaries (maximum 137 ns). Starts and ends remain strictly ordered and the corrected replay requires actual queue adjacency with only the historically allowed activation conversion, exact shape geometry, one complete wave, and exact shape/wave census. Profiler endpoints were not moved. The unchanged first reducer, its failure, v2 diff, raw command receipts and six passing refusal/overlap fixtures remain available. Only compact data were read.

Next: root reviews this result and the separate keeper source draft before approving build, fenced keeper fixtures or device work.

The [public summary](I8PC-STAGE-EXPOSURE.json) binds the [complete compressed join](I8PC-STAGE-EXPOSURE.json.gz), preserving all736 dispatch joins and original private-source hashes without publishing kernel or model contents.

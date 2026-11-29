#include "common.h"
#include "speculative-mtp.h"
#include <cstring>

void common_speculative_mtp_pack_catchup(
        llama_batch & batch, const llama_batch & batch_in, int32_t n_embd, const float * h_tgt,
        const std::vector<std::vector<float>> & pending_h) {
    const auto n_seq = pending_h.size();
    const int32_t n_tokens = batch_in.n_tokens;
    const size_t row_bytes = (size_t) n_embd * sizeof(float);
    common_batch_clear(batch);

    // rows of sequences this drafter does not track (AK-DTREE-1 alternative tree paths, or rows
    // relabelled to -1 after an alternative won) are skipped. A kept row reads the target hidden state
    // of the previous batch row of its own sequence (each sequence is contiguous in the batch), the first
    // row of a sequence reads the pending state of the previous run. With every row kept this is exactly
    // the former right-shift-by-one copy followed by the pending overwrite.
    {
        // [AK-DTREE-2] previous row of the same sequence (not k-1: an accepted tree path is not contiguous)
        std::vector<int32_t> prev_row(n_seq, -1);
        for (int k = 0; k < n_tokens; ++k) {
            const llama_seq_id s = batch_in.seq_id[k][0];
            if (s < 0 || s >= (llama_seq_id) n_seq) {
                continue;
            }
            common_batch_add(batch, batch_in.token[k], batch_in.pos[k], { s }, 0);
            const float * h_row = prev_row[s] < 0 ? pending_h[s].data() : h_tgt + (size_t) prev_row[s] * n_embd;
            prev_row[s] = k;
            std::memcpy(batch.embd + (size_t) (batch.n_tokens - 1) * n_embd, h_row, row_bytes);
        }
    }

}

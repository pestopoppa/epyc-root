#include "common.h"
#include "speculative-mtp.h"

#include <algorithm>
#include <array>
#include <cstdio>
#include <dlfcn.h>

int main() {
    Dl_info provider{};
    if (!dladdr(reinterpret_cast<const void *>(&common_speculative_mtp_pack_catchup), &provider)) {
        return 2;
    }
    std::printf("compiled_provider=%s\n", provider.dli_fname);
    constexpr int32_t width = 4;
    constexpr int32_t capacity = 7;
    using hidden = std::array<float, width>;

    llama_batch target = llama_batch_init(capacity, 0, 1);
    llama_batch draft = llama_batch_init(capacity, width, 1);
    std::array<llama_token, capacity> draft_tokens;
    draft.token = draft_tokens.data();

    const std::vector<std::vector<float>> pending = {
        { 0.25f, -3.0f, 1.5f, 2.0f },
        { -1.5f, 0.0f, 0.75f, -2.0f },
    };
    const hidden zeros = {};
    const std::array<float, capacity * width> target_hidden = {
        1.0f, 2.0f, 3.0f, 4.0f,
        5.0f, 6.0f, 7.0f, 8.0f,
        9.0f, 10.0f, 11.0f, 12.0f,
        13.0f, 14.0f, 15.0f, 16.0f,
        17.0f, 18.0f, 19.0f, 20.0f,
        21.0f, 22.0f, 23.0f, 24.0f,
        25.0f, 26.0f, 27.0f, 28.0f,
    };
    const auto target_row = [&](int32_t row) { return target_hidden.data() + row * width; };

    // The other sequence continues. This sequence starts cold with nonzero stale carry.
    common_batch_add(target, 10, 7, { 1 }, true);
    common_batch_add(target, 11, 0, { 0 }, true);
    common_batch_add(target, 12, 7, { -1 }, true); // rejected tree row
    common_batch_add(target, 13, 8, { 1 }, true);
    common_batch_add(target, 14, 1, { 0 }, true);
    common_batch_add(target, 15, 0, { 2 }, true); // sequence outside the drafter
    common_batch_add(target, 16, 9, { 1 }, true);

    common_speculative_mtp_pack_catchup(draft, target, width, target_hidden.data(), pending);

    const auto row_matches = [&](int32_t row, int32_t original, const float * expected) {
        const float * result = draft.embd + row * width;
        return draft.token[row] == target.token[original] && draft.pos[row] == target.pos[original] &&
               draft.n_seq_id[row] == 1 && draft.seq_id[row][0] == target.seq_id[original][0] &&
               draft.logits[row] == 0 && std::equal(result, result + width, expected);
    };

    bool valid = true;
    const auto check = [&](const char * name, bool ok) {
        std::printf("%s=%s\n", name, ok ? "PASS" : "FAIL");
        valid &= ok;
    };
    check("filtered_rows_and_order", draft.n_tokens == 5 &&
          draft.token[0] == 10 && draft.token[1] == 11 && draft.token[2] == 13 &&
          draft.token[3] == 14 && draft.token[4] == 16);
    check("seq1_nonzero_carry", row_matches(0, 0, pending[1].data()));
    check("seq0_cold_position_zero", row_matches(1, 1, zeros.data()));
    check("nonadjacent_same_seq_continuation", row_matches(2, 3, target_row(0)) &&
          row_matches(3, 4, target_row(1)) && row_matches(4, 6, target_row(3)));

    // Reuse the same batch, switching which sequence starts at position zero.
    common_batch_clear(target);
    common_batch_add(target, 20, 0, { 1 }, true);
    common_batch_add(target, 21, 6, { 0 }, true);
    common_speculative_mtp_pack_catchup(draft, target, width, target_hidden.data(), pending);
    check("reused_batch_row_count", draft.n_tokens == 2);
    check("seq1_cold_position_zero", row_matches(0, 0, zeros.data()));
    check("seq0_nonzero_carry_isolation", row_matches(1, 1, pending[0].data()));

    draft.token = nullptr;
    llama_batch_free(draft);
    llama_batch_free(target);
    if (!valid) {
        std::fputs("MTP catch-up packing changed at a cold start, continuation, or filtered row\n", stderr);
        return 1;
    }

    std::puts("MTP catch-up packing: two cold starts, rolling continuations and filtered rows passed");
    return 0;
}

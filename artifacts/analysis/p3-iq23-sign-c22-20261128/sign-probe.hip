// Offline gfx90a code generation only. Each program runs the same two signed
// words through one algorithm. The loads and store keep operands observable.
using int8_t = signed char;
using uint8_t = unsigned char;
using uint32_t = unsigned int;
using uint64_t = unsigned long long;
#include "pinned-device-helpers.inc"

struct Words {
    uint32_t low;
    uint32_t high;
};

static __attribute__((device, always_inline)) inline Words incumbent(Words grid, uint8_t raw, bool parity) {
    const uint32_t signs = parity ? unpack_ksigns(raw) : 0;
    const uint32_t low_selector = parity ? signs & 0x08040201u
        : ((raw & 0x03u) << 7) | ((raw & 0x0Cu) << 21);
    const uint32_t high_selector = parity ? signs & 0x80402010u
        : ((raw & 0x30u) << 3) | ((raw & 0xC0u) << 17);
    const uint32_t signs0 = __vcmpne4(low_selector, 0);
    const uint32_t signs1 = __vcmpne4(high_selector, 0);
    return {uint32_t(__vsub4(grid.low ^ signs0, signs0)),
            uint32_t(__vsub4(grid.high ^ signs1, signs1))};
}

static __attribute__((device, always_inline)) inline Words candidate(Words grid, uint8_t raw, bool parity) {
    const uint32_t signs = parity ? ggml_hip_unpack_ksigns_rep(raw) : uint32_t(raw) * 0x01010101u;
    return {uint32_t(ggml_hip_apply_signs_nz_swar(grid.low, signs, 0x08040201u)),
            uint32_t(ggml_hip_apply_signs_nz_swar(grid.high, signs, 0x80402010u))};
}

extern "C" __attribute__((global)) void incumbent_parity(const Words * grid, const uint8_t * signs, Words * result) {
    const unsigned lane = __builtin_amdgcn_workitem_id_x();
    result[lane] = incumbent(grid[lane], signs[lane], true);
}
extern "C" __attribute__((global)) void candidate_parity(const Words * grid, const uint8_t * signs, Words * result) {
    const unsigned lane = __builtin_amdgcn_workitem_id_x();
    result[lane] = candidate(grid[lane], signs[lane], true);
}
extern "C" __attribute__((global)) void incumbent_direct(const Words * grid, const uint8_t * signs, Words * result) {
    const unsigned lane = __builtin_amdgcn_workitem_id_x();
    result[lane] = incumbent(grid[lane], signs[lane], false);
}
extern "C" __attribute__((global)) void candidate_direct(const Words * grid, const uint8_t * signs, Words * result) {
    const unsigned lane = __builtin_amdgcn_workitem_id_x();
    result[lane] = candidate(grid[lane], signs[lane], false);
}

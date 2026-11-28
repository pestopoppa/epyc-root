// The include is generated from the pinned source files by prepare-oracle.py.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <limits>
#include <sched.h>
#include <sys/resource.h>

#include "pinned-helpers.inc"

constexpr uint32_t lo_mask = 0x08040201;
constexpr uint32_t hi_mask = 0x80402010;

static uint32_t incumbent(uint32_t grid, uint32_t rep, unsigned raw, bool parity, bool high) {
    const uint32_t lanes = parity ? rep & (high ? hi_mask : lo_mask)
        : high ? ((raw & 0x30) << 3) | ((raw & 0xC0) << 17)
               : ((raw & 0x03) << 7) | ((raw & 0x0C) << 21);
    const uint32_t mask = __vcmpne4(lanes, 0);
    return __vsub4(grid ^ mask, mask);
}

// Independent definition: count the seven encoded signs, multiply each signed lane
// by +/-1 in a wide integer, clamp, and serialize four independent byte results.
static unsigned reference_signs(unsigned raw) {
    unsigned negatives = 0;
    for (unsigned lane = 0; lane < 7; ++lane) {
        negatives += (raw >> lane) & 1;
    }
    return (raw % 128) + (negatives % 2) * 128;
}

static uint32_t reference(uint32_t grid, unsigned signs, unsigned offset) {
    uint32_t result = 0;
    for (unsigned lane = 0; lane < 4; ++lane) {
        unsigned value = (grid >> (8 * lane)) % 256;
        int magnitude = value < 128 ? int(value) : int(value) - 256;
        int signed_value = signs & (1u << (offset + lane)) ? -magnitude : magnitude;
        int c22_signed_value = std::clamp(signed_value, -128, 127);
        result |= uint32_t(uint8_t(c22_signed_value)) << (8 * lane);
    }
    return result;
}

struct Comparison {
    uint32_t stock;
    uint32_t swar;
    uint32_t oracle;

    bool match() const { return stock == oracle && swar == oracle; }
};

static Comparison compare(uint32_t grid, unsigned raw, bool parity, bool high) {
    const uint32_t stock_rep = parity ? unpack_ksigns(raw) : 0;
    const uint32_t new_rep = parity ? ggml_hip_unpack_ksigns_rep(raw) : raw * 0x01010101u;
    return {
        incumbent(grid, stock_rep, raw, parity, high),
        uint32_t(ggml_hip_apply_signs_nz_swar(grid, new_rep, high ? hi_mask : lo_mask)),
        reference(grid, parity ? reference_signs(raw) : raw, high ? 4 : 0),
    };
}

struct Grid {
    const char * type;
    const uint64_t * iq2;
    const uint32_t * iq3;
    unsigned size;
    bool parity;
    bool caller_high_bit_can_be_set;
};

static void mismatch(const char * type, const char * scope, unsigned low_index,
                     unsigned high_index, unsigned sign, unsigned half, uint32_t word, Comparison c) {
    std::printf("mismatch\t%s\t%s\t%u\t%u\t%u\t%u\t%08x\t%08x\t%08x\t%08x\n",
                type, scope, low_index, high_index, sign, half, word, c.stock, c.swar, c.oracle);
}

int main(int argc, char ** argv) {
    if (argc != 3) {
        return 2;
    }
    const unsigned low_cpu = std::strtoul(argv[1], nullptr, 10);
    const unsigned high_cpu = std::strtoul(argv[2], nullptr, 10);
    static_assert(sizeof(int) == 4);
    cpu_set_t mask;
    if (sched_getaffinity(0, sizeof(mask), &mask) || CPU_COUNT(&mask) == 0 ||
            getpriority(PRIO_PROCESS, 0) != 19) {
        return 2;
    }
    for (unsigned cpu = 0; cpu < CPU_SETSIZE; ++cpu) {
        if (CPU_ISSET(cpu, &mask)) {
            if (cpu < low_cpu || cpu > high_cpu) {
                return 2;
            }
            std::printf("affinity\t%u\n", cpu);
        }
    }

    unsigned parity_mismatches = 0;
    for (unsigned raw = 0; raw < 256; ++raw) {
        uint32_t actual_table = unsigned(ksigns_iq2xs[raw % 128]) * 0x01010101u;
        uint32_t stock = unpack_ksigns(raw);
        uint32_t swar = ggml_hip_unpack_ksigns_rep(raw);
        uint32_t oracle = reference_signs(raw) * 0x01010101u;
        if (stock != actual_table || stock != oracle || swar != oracle) {
            ++parity_mismatches;
            std::printf("parity_mismatch\t%u\t%08x\t%08x\t%08x\t%08x\n", raw, actual_table, stock, swar, oracle);
        }
    }
    std::printf("parity\t256\t%u\n", parity_mismatches);

    const std::array grids = {
        Grid{"IQ2_XXS", iq2xxs_grid, nullptr, 256, true, true},
        Grid{"IQ2_XS", iq2xs_grid, nullptr, 512, true, false},
        Grid{"IQ2_S", iq2s_grid, nullptr, 1024, false, false},
        Grid{"IQ3_XXS", nullptr, iq3xxs_grid, 256, true, true},
        Grid{"IQ3_S", nullptr, iq3s_grid, 512, false, false},
    };
    unsigned mismatches = parity_mismatches;
    for (const Grid & grid : grids) {
        unsigned min_byte = 255;
        unsigned max_byte = 0;
        unsigned zero_lanes = 0;
        unsigned minimum_lanes = 0;
        for (unsigned index = 0; index < grid.size; ++index) {
            const uint64_t word = grid.iq2 ? grid.iq2[index] : grid.iq3[index];
            for (unsigned lane = 0; lane < (grid.iq2 ? 8u : 4u); ++lane) {
                unsigned value = (word >> (8 * lane)) % 256;
                min_byte = std::min(min_byte, value);
                max_byte = std::max(max_byte, value);
                zero_lanes += value == 0;
                minimum_lanes += value == 128;
            }
        }
        if (min_byte == 0 || max_byte > 127) {
            return 3;
        }

        const unsigned signs = grid.parity ? 128 : 256;
        const unsigned raw_signs = grid.caller_high_bit_can_be_set ? 256 : signs;
        unsigned pairs = 0;
        for (unsigned raw = 0; raw < raw_signs; ++raw) {
            // IQ2 has two halves in one 64-bit entry. IQ3 independently selects
            // each four-byte table entry, so also exhaust the joint input space.
            for (unsigned low = 0; low < grid.size; ++low) {
                const uint32_t lo = grid.iq2 ? uint32_t(grid.iq2[low]) : grid.iq3[low];
                const Comparison a = compare(lo, raw, grid.parity, false);
                const unsigned high_begin = grid.iq2 ? low : 0;
                const unsigned high_end = grid.iq2 ? low + 1 : grid.size;
                for (unsigned high = high_begin; high < high_end; ++high) {
                    const uint32_t hi = grid.iq2 ? grid.iq2[high] >> 32 : grid.iq3[high];
                    const Comparison b = compare(hi, raw, grid.parity, true);
                    ++pairs;
                    if (!a.match()) {
                        ++mismatches;
                        mismatch(grid.type, "table", low, high, raw, 0, lo, a);
                    }
                    if (!b.match()) {
                        ++mismatches;
                        mismatch(grid.type, "table", low, high, raw, 1, hi, b);
                    }
                }
            }
        }
        const unsigned canonical = grid.size * (grid.iq2 ? 1 : grid.size) * signs;
        std::printf("table\t%s\t%u\t%u\t%u\t%u\t%u\t%u\t%u\t%u\t%u\n",
                    grid.type, grid.size, signs, raw_signs, canonical, pairs, min_byte, max_byte,
                    zero_lanes, minimum_lanes);
    }

    // Exhaust every adjacent pair of legal magnitudes at each boundary, for
    // all four-lane sign patterns and for two adversarial surrounding values.
    unsigned stress = 0;
    for (unsigned boundary = 0; boundary < 3; ++boundary) {
        for (unsigned first = 1; first <= 127; ++first) {
            for (unsigned second = 1; second <= 127; ++second) {
                for (unsigned filler : {1u, 127u}) {
                    const unsigned shift = 8 * boundary;
                    const uint32_t word = ((filler * 0x01010101u) & ~(0xffffu << shift))
                                        | (first << shift) | (second << (shift + 8));
                    for (unsigned sign = 0; sign < 16; ++sign) {
                        ++stress;
                        const Comparison c = compare(word, sign, false, false);
                        if (!c.match()) {
                            ++mismatches;
                            mismatch("synthetic", "adjacent-positive", first, second, sign, boundary, word, c);
                        }
                    }
                }
            }
        }
    }
    std::printf("stress\t%u\n", stress);

    // Exercise one excluded lane at every position, all 16 sign patterns,
    // and all combinations of 1 and 127 in the three other lanes.
    for (unsigned invalid : {0u, 128u}) {
        for (unsigned position = 0; position < 4; ++position) {
            for (unsigned surrounding = 0; surrounding < 8; ++surrounding) {
                uint32_t word = 0;
                unsigned bit = 0;
                for (unsigned lane = 0; lane < 4; ++lane) {
                    unsigned magnitude = lane == position ? invalid
                        : (surrounding >> bit++) & 1 ? 127 : 1;
                    word |= magnitude << (8 * lane);
                }
                for (unsigned sign = 0; sign < 16; ++sign) {
                    const Comparison c = compare(word, sign, false, false);
                    if (c.stock != c.oracle) {
                        ++mismatches;
                    }
                    std::printf("excluded\t%u\t%u\t%u\t%u\t%08x\t%08x\t%08x\t%08x\n",
                                invalid, position, surrounding, sign, word, c.stock, c.swar, c.oracle);
                }
            }
        }
    }
    std::printf("mismatch_count\t%u\n", mismatches);
    return mismatches != 0;
}

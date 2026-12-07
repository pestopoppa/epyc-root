#pragma once

#include <stdint.h>

#ifndef AKX_WAVE64_PROBE_ENABLE
#define AKX_WAVE64_PROBE_ENABLE 1
#endif

#if defined(__HIPCC__)
#include <hip/hip_runtime.h>
#define AKX_WAVE64_INLINE __host__ __device__ __forceinline__
#else
#define AKX_WAVE64_INLINE inline
#endif

namespace akx_wave64 {

struct Record {
    uint64_t t_start;
    uint64_t t_end;
    uint32_t wave_id;  // Local wave ID; the buffer segment identifies its block.
    uint32_t stage_id;
};
static_assert(sizeof(Record) == 24, "Trace records must remain compact");

struct Dim3 {
    uint32_t x, y, z;
};

// Widen before multiplying, including for large 3D grids.
AKX_WAVE64_INLINE uint64_t linear_id(Dim3 id, Dim3 extent) {
    return id.x + uint64_t(extent.x) * (id.y + uint64_t(extent.y) * id.z);
}

AKX_WAVE64_INLINE uint64_t waves_per_block(Dim3 block) {
    return (uint64_t(block.x) * block.y * block.z + 63) >> 6;
}

AKX_WAVE64_INLINE uint64_t clock_now() {
#if AKX_WAVE64_PROBE_ENABLE && defined(__HIP_DEVICE_COMPILE__)
    return __builtin_amdgcn_s_memrealtime();
#else
    return 0;
#endif
}

// Call at wave-uniform stage boundaries, with one uint32_t cursor = 0 per
// wave (identical in every lane). Only this cursor persists between stamps;
// uniform calls let the compiler retain it in an SGPR. Start with clock_now().
// Caller owns total_slots actual Record elements, partitioned into per-wave
// segments of max_records_per_wave. No barriers or scratch storage are needed.
AKX_WAVE64_INLINE void write_stamp(
    Record* records, uint64_t total_slots, uint32_t max_records_per_wave,
    uint32_t& cursor, uint64_t global_wave_id, uint32_t wave_id,
    uint32_t lane_id, uint32_t stage_id, uint64_t t_start, uint64_t t_end) {
#if AKX_WAVE64_PROBE_ENABLE
    if (cursor >= max_records_per_wave) return;  // Saturate; never wrap.
    const uint32_t slot = cursor++;
    // Divide first: even an overflowing global_wave_id * capacity is rejected.
    if (!records || slot >= total_slots ||
        global_wave_id > (total_slots - 1 - slot) / max_records_per_wave) return;
    const uint64_t idx = global_wave_id * max_records_per_wave + slot;
    if (lane_id == 0) records[idx] = {t_start, t_end, wave_id, stage_id};
#endif
}

AKX_WAVE64_INLINE void stamp(
    Record* records, uint64_t total_slots, uint32_t max_records_per_wave,
    uint32_t& cursor, uint32_t stage_id, uint64_t t_start) {
#if AKX_WAVE64_PROBE_ENABLE && defined(__HIP_DEVICE_COMPILE__)
    const Dim3 block = {blockDim.x, blockDim.y, blockDim.z};
    const uint64_t linear_tid = linear_id({threadIdx.x, threadIdx.y, threadIdx.z}, block);
    const uint32_t wave_id = uint32_t(linear_tid >> 6);
    const uint32_t lane_id = uint32_t(linear_tid & 63);
    const uint64_t block_id = linear_id(
        {blockIdx.x, blockIdx.y, blockIdx.z}, {gridDim.x, gridDim.y, gridDim.z});
    const uint64_t global_wave_id = block_id * waves_per_block(block) + wave_id;
    const uint64_t t_end = clock_now();
    write_stamp(records, total_slots, max_records_per_wave, cursor,
                global_wave_id, wave_id, lane_id, stage_id, t_start, t_end);
#endif
}

}  // namespace akx_wave64

#undef AKX_WAVE64_INLINE

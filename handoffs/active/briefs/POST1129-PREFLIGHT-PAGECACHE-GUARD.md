---
schema: epyc.brief.v1
id: POST1129-PREFLIGHT-PAGECACHE-GUARD
box_text_sha: t:af65a573b184eb75
author: wrap-up
written: '2026-11-30'
accepted: owner
where:
- epyc-root:scripts/session/preflight_membw.sh
- epyc-root:progress/2026-11/2026-11-30-c25-overnight.md
approach: 'Parse /sys/devices/system/node/node*/meminfo in scripts/session/preflight_membw.sh to emit per-node MemFree and
  Inactive(file) MiB into epyc.preflight_membw.v1 JSON, emit a clear diagnostic warning when any node MemFree < 4 GiB alongside
  high Inactive(file), and add an opt-in --reclaim-stale-cache <dir> flag invoking os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED)
  on model files without needing root drop_caches. Add a focused pytest covering parsing, warning trigger, and fadvise helper.

  '
acceptance: scripts/session/preflight_membw.sh --out <tmp> emits per-node meminfo JSON and pytest unit tests for MemFree/Inactive(file)
  warning + POSIX_FADV_DONTNEED helper exit 0
non_goals:
- Do not mutate host sysctl vm.zone_reclaim_mode or invoke privileged /proc/sys/vm/drop_caches; do not auto-evict page cache
  unless --reclaim-stale-cache is explicitly passed.
tier: local
grounded:
  at: '2026-11-30'
  blobs:
    epyc-root:scripts/session/preflight_membw.sh: 9a695b9dafdacb6e6fb9d5c31a75fc77a84d4fdd
    epyc-root:progress/2026-11/2026-11-30-c25-overnight.md: 798ed5305992398f28eccc774fb023d60d67ce07
---

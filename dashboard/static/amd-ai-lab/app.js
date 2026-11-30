const grid = document.querySelector("[data-catalog-grid]");
const envelopeGrid = document.querySelector("[data-envelope-grid]");
const leversBody = document.querySelector("[data-levers-body]");
const trackPillsHost = document.querySelector("[data-track-pills]");
const asOfEl = document.querySelector("[data-as-of]");
const promptNoteEl = document.querySelector("[data-prompt-note]");
const dialog = document.querySelector("dialog");
const detail = document.querySelector("[data-detail]");

const esc = (value) =>
  String(value == null ? "" : value).replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );

let catalog = null;
let rows = [];
let records = [];
let levers = [];
let selected = null;
let filter = "all";
let trackView = "both";
let query = "";
let tab = "overview";
let mode = "unified";
let metric = "perreq";

const recordById = (id) => records.find((r) => r.id === id);

const facts = (pairs) =>
  '<div class="facts">' +
  pairs
    .map(
      ([k, v]) =>
        "<div><span>" + esc(k) + "</span><b>" + esc(v) + "</b></div>",
    )
    .join("") +
  "</div>";

function renderEnvelope() {
  if (!envelopeGrid || !catalog || !catalog.hardware_envelope) return;
  const hw = catalog.hardware_envelope;
  const gpu = hw.gpu || {};
  const cpu = hw.cpu || {};
  const tracks = catalog.tracks || {};
  const prod = tracks.production || {};
  const champ = tracks.champion || {};

  if (asOfEl && catalog.as_of) {
    asOfEl.textContent =
      (catalog.era && catalog.era.label ? catalog.era.label : "E22 era") +
      " · verified " +
      catalog.as_of;
  }
  if (trackPillsHost) {
    trackPillsHost.innerHTML =
      '<span class="track-pill prod">Production: ' +
      esc(prod.short_label || "Frozen v10") +
      " (" +
      esc(prod.commit || "ffc1bac82") +
      ")</span>" +
      '<span class="track-pill cand">Candidate: ' +
      esc(champ.short_label || "C25/C26") +
      " (" +
      esc(champ.tip_commit || "3e74a8ef1") +
      ")</span>";
  }
  if (promptNoteEl && catalog.prompt_sensitivity_note) {
    promptNoteEl.textContent = catalog.prompt_sensitivity_note;
  }

  const numaHtml = (cpu.numa_placement_rules || [])
    .map(
      (r) =>
        '<div class="env-pill"><span>' +
        esc(r.threads) +
        "</span><code>" +
        esc(r.flag) +
        '</code><div class="env-meta" style="margin-top:4px">' +
        esc(r.note) +
        "</div></div>",
    )
    .join("");

  envelopeGrid.innerHTML =
    '<article class="env-card">' +
      '<div class="env-head"><span class="eyebrow">GPU COMPUTE SURFACE</span><span class="chip">' +
      esc(gpu.arch || "gfx90a") +
      "</span></div>" +
      '<div class="env-big">' +
      esc(gpu.bandwidth_label || "~1,600 GB/s HBM2e") +
      "</div>" +
      '<div class="env-meta">' +
      esc(gpu.name || "AMD Instinct MI210") +
      " · " +
      esc(gpu.memory || "64 GiB HBM2e") +
      " · " +
      esc(gpu.stack || "ROCm 6.2") +
      "</div>" +
    "</article>" +
    '<article class="env-card">' +
      '<div class="env-head"><span class="eyebrow">CPU COMPUTE SURFACE (POST-2026-11-29 E22)</span><span class="chip chip-cpu">' +
      esc(cpu.speedup_vs_pre_e22 || "3.2–3.5×") +
      "</span></div>" +
      '<div class="env-big">' +
      esc(cpu.socket_96t_gbs || "485.9–539.3 GB/s") +
      " <small>96T full socket</small></div>" +
      '<div class="env-meta">' +
      esc(cpu.topology || "") +
      "</div>" +
      '<div class="env-subgrid">' +
        '<div class="env-pill"><span>24T Quarter</span><strong>' +
        esc(cpu.quarter_24t_gbs || "") +
        "</strong></div>" +
        '<div class="env-pill"><span>48T Half</span><strong>' +
        esc(cpu.half_48t_gbs || "") +
        "</strong></div>" +
        '<div class="env-pill"><span>96T Socket</span><strong>' +
        esc(cpu.socket_96t_gbs || "") +
        "</strong></div>" +
      "</div>" +
    "</article>" +
    (numaHtml
      ? '<article class="env-card full">' +
          '<div class="env-head"><span class="eyebrow">OPTIMAL E22 NUMA PLACEMENT RULES</span><span class="muted">Verified on NPS4 DDR5-5600</span></div>' +
          '<div class="env-subgrid">' +
          numaHtml +
          "</div></article>"
      : "");
}

function primaryHeadline(row) {
  if (trackView === "production") {
    return {
      value: row.v10_display || "—",
      label: "Frozen Production v10 · " + (row.workload || ""),
    };
  }
  if (row.status === "in_flight") {
    return {
      value: row.gain_display || "In-flight",
      label: row.candidate_display || "In-flight hybrid milestone",
    };
  }
  if (row.status === "pre_e22") {
    return {
      value: row.v10_display || "—",
      label: "Pre-E22 baseline · pending post-E22 re-bench",
    };
  }
  return {
    value: row.candidate_display || row.v10_display || "—",
    label:
      "C25/C26 Candidate · " +
      (row.workload || "") +
      (row.candidate_peak ? " · peak " + row.candidate_peak : ""),
  };
}

function surfaceChip(row) {
  if (row.surface === "gpu") return '<span class="chip">MI210 GPU</span>';
  if (row.surface === "cpu") {
    return row.status === "pre_e22"
      ? '<span class="chip chip-pre">EPYC CPU · PRE-E22</span>'
      : '<span class="chip chip-cpu">EPYC 9655 CPU</span>';
  }
  return '<span class="chip chip-hybrid">HYBRID · IN-FLIGHT</span>';
}

function renderCard(row) {
  const head = primaryHeadline(row);
  const gainCls =
    row.status === "in_flight"
      ? "gain-pill amber"
      : row.status === "pre_e22"
        ? "gain-pill muted"
        : "gain-pill";
  const compareHtml =
    trackView === "both"
      ? '<div class="track-compare">' +
          '<div class="track-col prod"><span>Frozen v10</span><strong>' +
          esc(row.v10_display || "—") +
          "</strong></div>" +
          '<div class="track-col cand"><span>C25/C26 Candidate</span><strong>' +
          esc(row.candidate_display || "—") +
          "</strong></div>" +
        "</div>"
      : "";

  return (
    '<article class="card' +
    (row.status === "in_flight" ? " is-inflight" : "") +
    '">' +
      '<div class="card-top"><span class="family">' +
      esc(row.family) +
      "</span>" +
      surfaceChip(row) +
      "</div>" +
      "<h3>" +
      esc(row.model) +
      "</h3>" +
      '<div class="card-recipe"><span>WEIGHT QUANTIZATION</span><strong>' +
      esc(row.quant) +
      "</strong><small>" +
      esc(row.spec) +
      "</small></div>" +
      '<div class="metric"><strong>' +
      esc(head.value) +
      "</strong></div>" +
      '<div class="metric-note" style="margin-bottom:8px">' +
      esc(head.label) +
      "</div>" +
      (row.gain_display
        ? '<div><span class="' +
          gainCls +
          '">' +
          esc(row.gain_display) +
          "</span></div>"
        : "") +
      compareHtml +
      '<div class="card-specs">' +
        (row.prefill_display && row.prefill_display !== "—"
          ? "<span>Prefill <b>" + esc(row.prefill_display) + "</b></span>"
          : "") +
        (row.memory_display
          ? "<span>Footprint <b>" + esc(row.memory_display) + "</b></span>"
          : "") +
      "</div>" +
      '<div class="card-foot"><span>' +
      esc(
        row.status === "in_flight"
          ? "Next milestone"
          : row.status === "pre_e22"
            ? "Pre-E22 baseline"
            : "Verified E22",
      ) +
      '</span><button data-model="' +
      esc(row.id) +
      '">Explore workspace →</button></div>' +
    "</article>"
  );
}

function renderCatalog() {
  const q = query.trim().toLowerCase();
  const visible = rows.filter((r) => {
    if (filter !== "all" && r.surface !== filter) return false;
    if (!q) return true;
    const hay = [
      r.model,
      r.family,
      r.quant,
      r.spec,
      r.workload,
      r.public_summary,
      r.notes,
      r.surface,
    ]
      .join(" ")
      .toLowerCase();
    return hay.includes(q);
  });

  if (!visible.length) {
    grid.innerHTML =
      '<div class="empty">No models match this filter. Clear the search or choose another surface.</div>';
    return;
  }

  const groups = [
    {
      key: "gpu",
      title: "AMD Instinct MI210 (64 GiB HBM2e · ROCm 6.2)",
      subtitle: "~1,600 GB/s HBM2e · LLMs, vision & speech",
      cls: "catalog-group",
    },
    {
      key: "cpu",
      title: "AMD EPYC 9655 CPU (96C/192T · DDR5-5600 E22)",
      subtitle: "485.9–539.3 GB/s socket · 125B–460B MoE, OCR & vision",
      cls: "catalog-group",
    },
    {
      key: "hybrid",
      title: "Hybrid MI210 + EPYC 9655 (In-Flight — Next Major Jump)",
      subtitle: "Active engineering milestones — not yet finalized benchmarks",
      cls: "catalog-group epyc",
    },
  ];

  grid.innerHTML = groups
    .map((g) => {
      const list = visible.filter((r) => r.surface === g.key);
      if (!list.length) return "";
      return (
        '<div class="catalog-section">' +
          '<div class="catalog-group-heading"><h3>' +
          esc(g.title) +
          "</h3><span>" +
          esc(g.subtitle) +
          "</span></div>" +
          '<div class="' +
          g.cls +
          '">' +
          list.map(renderCard).join("") +
          "</div></div>"
      );
    })
    .join("");
}

function renderLevers() {
  if (!leversBody) return;
  leversBody.innerHTML = levers
    .map(
      (l) =>
        "<tr>" +
          "<td><strong>" +
          esc(l.step) +
          "</strong></td>" +
          '<td><span class="chip ' +
          (l.surface === "cpu" ? "chip-cpu" : "") +
          '">' +
          esc(String(l.surface || "").toUpperCase()) +
          "</span></td>" +
          "<td><code>" +
          esc(l.commit) +
          "</code></td>" +
          "<td>" +
          esc(l.title) +
          "</td>" +
          "<td>" +
          esc(l.impact) +
          "</td>" +
          "<td>" +
          esc(l.gate) +
          "</td>" +
        "</tr>",
    )
    .join("");
}

function legacyStudyFor(row) {
  if (!row.legacy_catalog_id) return null;
  const rec = recordById(row.legacy_catalog_id);
  if (!rec) return null;
  if (Array.isArray(rec.study) && rec.study.length) return { kind: "heatmap", rec };
  if (Array.isArray(rec.matrix) && rec.matrix.length) return { kind: "table", rec };
  return null;
}

function renderHeatmap(rec) {
  const study = rec.study || [];
  const ls = [...new Set(study.map((s) => s.L))];
  const nps = [...new Set(study.map((s) => s.np))];
  const fieldMap = {
    perreq: { key: "perreq_med", label: "Per-request decode (tok/s)", fmt: (v) => Number(v).toFixed(1) },
    aggregate: { key: "agg_decode", label: "Wall-clock aggregate (tok/s)", fmt: (v) => Number(v).toFixed(1) },
    accept: { key: "draft_accept", label: "Draft acceptance ratio (not answer accuracy)", fmt: (v) => (Number(v) * 100).toFixed(1) + "%" },
    vram: { key: "vram_gib", label: "Whole-device VRAM (GiB)", fmt: (v) => Number(v).toFixed(1) },
  };
  const fm = fieldMap[metric] || fieldMap.perreq;
  const armRows = study.filter((s) => s.arm === mode);
  const vals = armRows
    .map((s) => Number(s[fm.key]))
    .filter((n) => Number.isFinite(n) && n > 0);
  const maxVal = Math.max(...vals, 1);

  const head =
    "<tr><th>np \\ Gen limit L</th>" +
    ls.map((l) => "<th>" + Math.round(Number(l) / 1024) + "k</th>").join("") +
    "</tr>";
  const body = nps
    .map((np) => {
      const cells = ls
        .map((l) => {
          const cell = armRows.find((s) => s.np === np && s.L === l);
          const raw = cell ? cell[fm.key] : "";
          const num = Number(raw);
          if (!cell || raw === "" || !Number.isFinite(num)) {
            return '<td class="missing">' + esc(cell && cell.agg_decode ? cell.agg_decode : "n/a") + "</td>";
          }
          const alpha = (0.14 + 0.62 * (num / maxVal)).toFixed(2);
          return (
            '<td style="background:rgba(166,139,250,' +
            alpha +
            ')">' +
            esc(fm.fmt(num)) +
            "<small>ctx " +
            esc(cell.c) +
            "</small></td>"
          );
        })
        .join("");
      return "<tr><th>np=" + esc(np) + "</th>" + cells + "</tr>";
    })
    .join("");

  return (
    '<div class="controls">' +
      '<div class="segments" aria-label="KV layout">' +
        '<button data-control="mode" data-value="unified" class="' + (mode === "unified" ? "active" : "") + '">Unified KV</button>' +
        '<button data-control="mode" data-value="split" class="' + (mode === "split" ? "active" : "") + '">Split KV</button>' +
      "</div>" +
      '<div class="segments" aria-label="Metric">' +
        '<button data-control="metric" data-value="perreq" class="' + (metric === "perreq" ? "active" : "") + '">Per-request</button>' +
        '<button data-control="metric" data-value="aggregate" class="' + (metric === "aggregate" ? "active" : "") + '">Aggregate</button>' +
        '<button data-control="metric" data-value="accept" class="' + (metric === "accept" ? "active" : "") + '">Accept %</button>' +
        '<button data-control="metric" data-value="vram" class="' + (metric === "vram" ? "active" : "") + '">VRAM GiB</button>' +
      "</div>" +
    "</div>" +
    '<div class="table-scroll"><table class="heatmap"><caption>Historical frozen v10 study · ' +
    esc(fm.label) +
    " · " +
    esc(mode) +
    " KV (n=1 per cell, exploratory)</caption><thead>" +
    head +
    "</thead><tbody>" +
    body +
    "</tbody></table></div>"
  );
}

function renderCompareBars(row) {
  const a = Number(row.v10_numeric);
  const b = Number(row.candidate_numeric);
  if (
    !Number.isFinite(a) ||
    !Number.isFinite(b) ||
    a <= 0 ||
    b <= 0 ||
    row.status === "in_flight" ||
    row.unit === "ms median" ||
    row.unit === "s/image" ||
    row.unit === "pages parallel"
  ) {
    return "";
  }
  const top = Math.max(a, b, 1);
  return (
    '<div class="compare-bars">' +
      '<div class="bar-row"><span>Frozen v10</span><div class="bar-track"><div class="bar v10" style="width:' +
      ((a / top) * 100).toFixed(1) +
      '%"></div></div><strong>' +
      esc(row.v10_display) +
      "</strong></div>" +
      '<div class="bar-row"><span>C25/C26 Candidate</span><div class="bar-track"><div class="bar cand" style="width:' +
      ((b / top) * 100).toFixed(1) +
      '%"></div></div><strong style="color:var(--mint)">' +
      esc(row.candidate_display) +
      "</strong></div>" +
    "</div>"
  );
}

function renderDetail() {
  if (!selected) return;
  const legacy = legacyStudyFor(selected);
  const tabsList = [
    ["overview", "E22 Comparison & Cells"],
    ...(legacy ? [["legacy", "Historical v10 Study"]] : []),
    ["notes", "Methodology & Notes"],
  ];
  if (!tabsList.some(([id]) => id === tab)) tab = "overview";

  let panelHtml = "";
  if (tab === "overview") {
    const depthRows = (selected.depth_points || [])
      .map(
        (p) =>
          "<tr><td>" +
          esc(p.label) +
          "</td><td>" +
          esc(p.v10) +
          "</td><td>" +
          esc(p.candidate) +
          "</td></tr>",
      )
      .join("");
    panelHtml =
      renderCompareBars(selected) +
      "<h3>Measured breakdown</h3>" +
      '<div class="table-scroll"><table class="data-table performance-grid">' +
        "<thead><tr><th>Configuration / Context Cell</th><th>Frozen Production v10</th><th>Unified C25/C26 Candidate</th></tr></thead>" +
        "<tbody>" +
        depthRows +
        "</tbody></table></div>" +
      facts([
        ["Compute surface", selected.surface === "gpu" ? "AMD Instinct MI210 (64 GiB HBM2e)" : selected.surface === "cpu" ? "AMD EPYC 9655 (96C/192T DDR5-5600)" : "Hybrid MI210 + EPYC 9655"],
        ["Weight quantization", selected.quant],
        ["Acceleration / Recipe", selected.spec],
        ["Prefill throughput", selected.prefill_display || "—"],
        ["Memory footprint", selected.memory_display || "—"],
        ["Verification status", selected.status === "in_flight" ? "In-flight engineering milestone" : selected.status === "pre_e22" ? "Pre-E22 baseline" : "Verified post-2026-11-29 E22"],
      ]);
  } else if (tab === "legacy" && legacy) {
    if (legacy.kind === "heatmap") {
      panelHtml =
        "<h3>" + esc(legacy.rec.title) + "</h3>" +
        "<p>" + esc(legacy.rec.detail) + "</p>" +
        renderHeatmap(legacy.rec);
    } else {
      const cols = legacy.rec.matrix_columns || [];
      const rowsHtml = (legacy.rec.matrix || [])
        .map(
          (r) =>
            "<tr>" + r.map((c) => "<td>" + esc(c) + "</td>").join("") + "</tr>",
        )
        .join("");
      panelHtml =
        "<h3>" + esc(legacy.rec.title) + "</h3>" +
        "<p>" + esc(legacy.rec.detail) + "</p>" +
        '<div class="table-scroll"><table class="data-table"><thead><tr>' +
        cols.map((c) => "<th>" + esc(c) + "</th>").join("") +
        "</tr></thead><tbody>" +
        rowsHtml +
        "</tbody></table></div>";
    }
  } else {
    panelHtml =
      "<h3>Engineering notes &amp; measurement discipline</h3>" +
      '<p class="note">' +
      esc(selected.notes || selected.public_summary) +
      "</p>" +
      "<p>" +
      esc((catalog && catalog.prompt_sensitivity_note) || "") +
      "</p>" +
      facts([
        ["Production kernel", (catalog.tracks && catalog.tracks.production ? catalog.tracks.production.tag + " (" + catalog.tracks.production.commit + ")" : "v10")],
        ["Champion candidate", (catalog.tracks && catalog.tracks.champion ? catalog.tracks.champion.wave_range + " (" + catalog.tracks.champion.tip_commit + ")" : "C25/C26")],
        ["Hardware era", (catalog.era && catalog.era.label) || "E22 DDR5-5600"],
        ["Evidence JSON", "Available via data/catalog.json"],
      ]);
  }

  detail.innerHTML =
    '<div class="detail-heading">' +
      surfaceChip(selected) +
      '<h2 id="detail-title">' +
      esc(selected.model) +
      "</h2>" +
      '<div class="detail-quant">WEIGHT QUANTIZATION<strong>' +
      esc(selected.quant) +
      "</strong> · " +
      esc(selected.spec) +
      "</div>" +
      "<p>" +
      esc(selected.public_summary) +
      "</p>" +
    "</div>" +
    '<div class="tabs" role="tablist">' +
      tabsList
        .map(
          ([id, label]) =>
            '<button data-tab="' +
            id +
            '" class="' +
            (tab === id ? "active" : "") +
            '" role="tab" aria-selected="' +
            (tab === id ? "true" : "false") +
            '">' +
            esc(label) +
            "</button>",
        )
        .join("") +
    "</div>" +
    '<div class="panel">' +
      panelHtml +
    "</div>";
}

document.addEventListener("click", (event) => {
  const filterBtn = event.target.closest("[data-filter]");
  if (filterBtn) {
    filter = filterBtn.dataset.filter;
    document.querySelectorAll("[data-filter]").forEach((b) => {
      const active = b === filterBtn;
      b.classList.toggle("active", active);
      b.setAttribute("aria-pressed", String(active));
    });
    renderCatalog();
    return;
  }

  const trackBtn = event.target.closest("[data-track]");
  if (trackBtn) {
    trackView = trackBtn.dataset.track;
    document.querySelectorAll("[data-track]").forEach((b) => {
      const active = b === trackBtn;
      b.classList.toggle("active", active);
      b.setAttribute("aria-pressed", String(active));
    });
    renderCatalog();
    return;
  }

  const modelBtn = event.target.closest("[data-model]");
  if (modelBtn) {
    selected = rows.find((r) => r.id === modelBtn.dataset.model);
    if (!selected) return;
    tab = "overview";
    renderDetail();
    dialog.showModal();
    return;
  }

  const tabBtn = event.target.closest("[data-tab]");
  if (tabBtn) {
    tab = tabBtn.dataset.tab;
    renderDetail();
    return;
  }

  const ctrlBtn = event.target.closest("[data-control]");
  if (ctrlBtn) {
    if (ctrlBtn.dataset.control === "mode") mode = ctrlBtn.dataset.value;
    if (ctrlBtn.dataset.control === "metric") metric = ctrlBtn.dataset.value;
    renderDetail();
    return;
  }

  if (event.target.closest("[data-close]") || event.target === dialog) {
    dialog.close();
  }
});

const searchInput = document.querySelector(".search input");
if (searchInput) {
  searchInput.addEventListener("input", (event) => {
    query = event.target.value;
    renderCatalog();
  });
}

fetch("data/catalog.json")
  .then((r) => r.json())
  .then((data) => {
    catalog = data;
    rows = Array.isArray(data.scoreboard) ? data.scoreboard : [];
    records = Array.isArray(data.records) ? data.records : [];
    levers = Array.isArray(data.levers) ? data.levers : [];
    renderEnvelope();
    renderCatalog();
    renderLevers();
  })
  .catch(() => {
    grid.innerHTML =
      '<div class="empty">Unable to load benchmark catalog (data/catalog.json).</div>';
  });

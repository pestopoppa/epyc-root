const grid = document.querySelector("[data-catalog-grid]");
const envelopeGrid = document.querySelector("[data-envelope-grid]");
const leversBody = document.querySelector("[data-levers-body]");
const leversFooter = document.querySelector("[data-levers-footer]");
const leversStatus = document.querySelector("[data-levers-status]");
const cudaRefsList = document.querySelector("[data-cuda-refs-list]");
const trackPillsHost = document.querySelector("[data-track-pills]");
const asOfEl = document.querySelector("[data-as-of]");
const promptNoteEl = document.querySelector("[data-prompt-note]");
const dialog = document.querySelector("dialog");
const detail = document.querySelector("[data-detail]");

const DEFAULT_HEADLINE_LEVERS = 6;
const KERNEL_REPO_URL = "https://github.com/pestopoppa/llama.cpp";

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
let leverEras = [];
let cudaFootnotes = [];
let footnoteById = new Map();
let showAllCurrentLevers = false;
let historyStage = 0; // 0 = top headlines; 1..leverEras.length = progressive reveal back to v1
let selected = null;
let filter = "all";
let trackView = "both";
let matrixTrack = "both";
let query = "";
let tab = "matrix";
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
    const prodUrl = prod.release_url || KERNEL_REPO_URL + "/releases";
    const champUrl = champ.repo_url || KERNEL_REPO_URL;
    trackPillsHost.innerHTML =
      '<a class="track-pill prod" href="' +
      esc(prodUrl) +
      '" target="_blank" rel="noopener noreferrer">Production: ' +
      esc(prod.short_label || "Frozen v10") +
      " (" +
      esc(prod.commit || "ffc1bac82") +
      ") ↗</a>" +
      '<a class="track-pill cand" href="' +
      esc(champUrl) +
      '" target="_blank" rel="noopener noreferrer">Candidate: ' +
      esc(champ.short_label || "C27-r10-GPU / C27-r7-CPU W14") +
      " ↗</a>";
  }
  if (promptNoteEl && catalog.prompt_sensitivity_note) {
    promptNoteEl.innerHTML =
      esc(catalog.prompt_sensitivity_note) +
      ' <a class="inline-link" href="' +
      esc((champ && champ.repo_url) || KERNEL_REPO_URL) +
      '" target="_blank" rel="noopener noreferrer">Browse kernels on GitHub ↗</a>';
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

  function renderEffBwBlock(eff, titleRight) {
    if (!eff || !Array.isArray(eff.tiers) || !eff.tiers.length) return "";
    const tiersHtml = eff.tiers
      .map((t) => {
        const pct = Math.max(2, Math.min(100, Number(t.pct) || 0));
        const hasRef =
          typeof t.cuda_ref_pct === "number" &&
          Number.isFinite(t.cuda_ref_pct) &&
          t.cuda_ref_pct > 0;
        const refPct = hasRef ? Math.max(2, Math.min(99, t.cuda_ref_pct)) : null;
        const kindCls = t.kind ? " kind-" + esc(t.kind) : "";
        const fnIds = Array.isArray(t.cuda_ref_footnotes) ? t.cuda_ref_footnotes : [];
        const fnObjs = fnIds.map((id) => footnoteById.get(id)).filter(Boolean);
        const primaryFn = fnObjs.length ? "#" + esc(fnObjs[0].id) : "#cuda-refs";
        const fnSupsHtml = fnObjs
          .map(
            (fn) =>
              '<a class="bw-fn-sup" href="#' +
              esc(fn.id) +
              '" title="' +
              esc(fn.title) +
              '">[' +
              esc(fn.num) +
              "]</a>",
          )
          .join("");
        const refLabelHtml = t.cuda_ref_label
          ? '<span class="bw-cuda-tag' +
            (hasRef ? "" : " na") +
            '">' +
            '<a class="bw-cuda-tag-link" href="' +
            primaryFn +
            '" title="Jump to CUDA reference methodology &amp; sources">' +
            esc(t.cuda_ref_label) +
            "</a>" +
            (fnSupsHtml ? " " + fnSupsHtml : "") +
            "</span>"
          : "";
        return (
          '<div class="bw-tier">' +
            '<div class="bw-tier-top"><span>' +
            esc(t.label) +
            '</span><strong class="' +
            kindCls.trim() +
            '">' +
            esc(t.value) +
            "</strong></div>" +
            '<div class="bw-bar-track">' +
              '<div class="bw-bar-fill' +
              kindCls +
              '" style="width:' +
              pct +
              '%"></div>' +
              (hasRef
                ? '<a class="bw-cuda-marker" href="' +
                  primaryFn +
                  '" style="left:' +
                  refPct +
                  '%" title="' +
                  esc(t.cuda_ref_label || "CUDA reference " + refPct + "%") +
                  ' — click for methodology &amp; sources" aria-label="' +
                  esc(t.cuda_ref_label || "CUDA reference " + refPct + "%") +
                  '"></a>'
                : "") +
            "</div>" +
            '<div class="bw-tier-foot">' +
              (t.note ? '<div class="bw-tier-note">' + esc(t.note) + "</div>" : "<div></div>") +
              refLabelHtml +
            "</div>" +
          "</div>"
        );
      })
      .join("");
    return (
      '<div class="bw-tier-list">' +
        '<div class="bw-tier-hdr"><span>Achieved Effective Bandwidth</span>' +
        '<span class="bw-hdr-right"><a class="bw-legend-red" href="#cuda-refs" title="How CUDA equivalent % of peak numbers were collected"><i aria-hidden="true"></i>CUDA eq. % peak <sup>?</sup></a> · <span>' +
        esc(titleRight || "") +
        "</span></span></div>" +
        tiersHtml +
      "</div>" +
      (eff.spec_callout
        ? '<div class="bw-callout">' + esc(eff.spec_callout) + "</div>"
        : "") +
      '<div class="bw-refs-link">' +
        esc(eff.cuda_ref_note || "Red markers show published CUDA % of HBM peak.") +
        ' <a href="#cuda-refs">Methodology &amp; sources ↓</a>' +
      "</div>"
    );
  }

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
      renderEffBwBlock(gpu.effective_bandwidth, "vs 1,638 GB/s HBM2e") +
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
      renderEffBwBlock(cpu.effective_bandwidth, "vs STREAM read_sum") +
    "</article>" +
    (numaHtml
      ? '<details class="env-card full env-accordion">' +
          '<summary class="env-accordion-summary">' +
            '<span class="eyebrow">OPTIMAL E22 NUMA PLACEMENT GUIDE (24T / 48T / 96T)</span>' +
            '<span class="muted">Click to expand NPS4 DDR5-5600 flags</span>' +
          "</summary>" +
          '<div class="env-subgrid" style="margin-top:12px">' +
          numaHtml +
          "</div></details>"
      : "");
}

function renderCudaRefs() {
  if (!cudaRefsList) return;
  if (!cudaFootnotes.length) {
    cudaRefsList.innerHTML =
      '<li class="fn-item">No CUDA reference footnotes loaded.</li>';
    return;
  }
  cudaRefsList.innerHTML = cudaFootnotes
    .map((fn) => {
      const sourcesHtml = (fn.sources || [])
        .map(
          (s) =>
            '<a class="fn-source-link" href="' +
            esc(s.url) +
            '" target="_blank" rel="noopener noreferrer">' +
            esc(s.label) +
            " ↗</a>",
        )
        .join("");
      return (
        '<li id="' +
        esc(fn.id) +
        '" class="fn-item">' +
          '<div class="fn-head">' +
            '<div class="fn-title-wrap">' +
              '<a class="fn-anchor" href="#' +
              esc(fn.id) +
              '" title="Direct shareable link to footnote [' +
              esc(fn.num) +
              ']">[' +
              esc(fn.num) +
              "]</a>" +
              "<h3>" +
              esc(fn.title) +
              "</h3>" +
            "</div>" +
            '<div class="fn-badges">' +
              (fn.ref_pct_label
                ? '<span class="fn-pct-pill">' + esc(fn.ref_pct_label) + "</span>"
                : "") +
              (fn.status
                ? '<span class="fn-status-pill">' + esc(fn.status) + "</span>"
                : "") +
            "</div>" +
          "</div>" +
          (fn.hardware_and_workload
            ? '<div class="fn-hw">' + esc(fn.hardware_and_workload) + "</div>"
            : "") +
          '<p class="fn-body">' +
          esc(fn.methodology) +
          "</p>" +
          (fn.caveat
            ? '<p class="fn-caveat"><strong>Normalization note:</strong> ' +
              esc(fn.caveat) +
              "</p>"
            : "") +
          '<div class="fn-foot">' +
            '<div class="fn-sources">' +
            sourcesHtml +
            "</div>" +
            '<a class="fn-back" href="#envelope">↑ Roofline</a>' +
          "</div>" +
        "</li>"
      );
    })
    .join("");
}

function primaryHeadline(row) {
  if (trackView === "production") {
    return {
      value: row.v10_display || "—",
      unit: "",
      label: "Frozen Production v10 · " + (row.workload || ""),
    };
  }
  if (row.status === "in_flight") {
    return {
      value: row.headline_value || row.gain_display || "In-flight",
      unit: row.headline_unit || "",
      label: row.candidate_display || "In-flight hybrid milestone",
    };
  }
  if (row.status === "pre_e22") {
    return {
      value: row.headline_value || row.v10_display || "—",
      unit: row.headline_unit || "",
      label: "Pre-E22 baseline · pending post-E22 re-bench",
    };
  }
  const champShort =
    (catalog && catalog.tracks && catalog.tracks.champion && catalog.tracks.champion.short_label) ||
    "C27-r11-GPU / C27-r7-CPU W14";
  return {
    value: row.headline_value || row.candidate_display || row.v10_display || "—",
    unit: row.headline_unit || "",
    label: champShort + " · " + (row.workload || ""),
  };
}

function surfaceChip(row) {
  if (row.surface === "gpu") return '<span class="chip">MI210 GPU</span>';
  if (row.surface === "cpu") {
    return row.status === "pre_e22"
      ? '<span class="chip chip-pre">EPYC CPU · PRE-E22</span>'
      : '<span class="chip chip-cpu">EPYC 9655 CPU</span>';
  }
  return row.status === "verified"
    ? '<span class="chip">HYBRID · MI210+CPU</span>'
    : '<span class="chip chip-hybrid">HYBRID · IN-FLIGHT</span>';
}

function renderLaneBox(title, v10Val, candVal) {
  if (trackView === "production") {
    return (
      '<div class="lane-box"><div class="lane-hdr"><span>' +
      esc(title) +
      '</span></div><div class="lane-single prod">' +
      esc(v10Val || "—") +
      "</div></div>"
    );
  }
  if (trackView === "champion") {
    return (
      '<div class="lane-box"><div class="lane-hdr"><span>' +
      esc(title) +
      '</span></div><div class="lane-single">' +
      esc(candVal || "—") +
      "</div></div>"
    );
  }
  return (
    '<div class="lane-box">' +
      '<div class="lane-hdr"><span>' +
      esc(title) +
      "</span></div>" +
      '<div class="lane-vals">' +
        "<div><small>Frozen v10</small><b>" +
        esc(v10Val || "—") +
        "</b></div>" +
        '<div><small>' +
        esc(
          (catalog && catalog.tracks && catalog.tracks.champion && catalog.tracks.champion.short_label) ||
            "C27-r10 / W14",
        ) +
        '</small><b class="cand">' +
        esc(candVal || "—") +
        "</b></div>" +
      "</div>" +
    "</div>"
  );
}

function renderCard(row) {
  const head = primaryHeadline(row);
  const gainCls =
    row.status === "in_flight"
      ? "gain-pill amber"
      : row.status === "pre_e22"
        ? "gain-pill muted"
        : "gain-pill";
  const ss = row.single_stream || { v10: row.v10_display, candidate: row.candidate_display };
  const cc = row.concurrent || null;

  return (
    '<article class="card' +
    (row.status === "in_flight" ? " is-inflight" : "") +
    '" data-card-model="' +
    esc(row.id) +
    '" tabindex="0" role="button" aria-label="Open ' +
    esc(row.model) +
    ' ctx × np matrix">' +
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
      "</strong>" +
      (head.unit ? "<span>" + esc(head.unit) + "</span>" : "") +
      "</div>" +
      '<div class="metric-note" style="margin-bottom:6px">' +
      esc(head.label) +
      "</div>" +
      (row.gain_display
        ? '<div><span class="' +
          gainCls +
          '">' +
          esc(row.gain_display) +
          "</span></div>"
        : "") +
      '<div class="stream-lanes">' +
        renderLaneBox("Single-Stream (np=1)", ss.v10, ss.candidate) +
        (cc
          ? renderLaneBox("Concurrent · " + (cc.label || "Multi-slot"), cc.v10, cc.candidate)
          : "") +
      "</div>" +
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
            : "Click card for ctx × np matrix",
      ) +
      '</span><button type="button" data-model="' +
      esc(row.id) +
      '">ctx × np matrix →</button></div>' +
    "</article>"
  );
}

function renderCatalog() {
  const q = query.trim().toLowerCase();
  const visible = rows.filter((r) => {
    if (filter !== "all" && r.surface !== filter) return false;
    if (!q) return true;
    const bp = r.bandwidth_profile || {};
    const hay = [
      r.model,
      r.family,
      r.quant,
      r.spec,
      r.workload,
      r.public_summary,
      r.notes,
      r.surface,
      bp.active_bytes,
      bp.realized_bw,
      bp.apparent_bw,
      bp.takeaway,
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
      subtitle: "~1,600 GB/s HBM2e · Single-stream & concurrent on one card",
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
      title: "Hybrid MI210 + EPYC 9655 (Live Verified & In-Flight)",
      subtitle: "MI210 HBM hot-expert cache + EPYC DDR5 serving for 125B–460B MoE models",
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

function renderLeverRows(list) {
  return list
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

function renderLevers() {
  if (!leversBody) return;
  const totalMilestones = leverEras.reduce(
    (sum, era) => sum + ((era.items && era.items.length) || 0),
    0,
  );
  const currentList =
    showAllCurrentLevers || levers.length <= DEFAULT_HEADLINE_LEVERS
      ? levers
      : levers.slice(0, DEFAULT_HEADLINE_LEVERS);

  if (historyStage === 0 || !leverEras.length) {
    leversBody.innerHTML = renderLeverRows(currentList);
  } else {
    const shownEras = leverEras.slice(0, historyStage);
    leversBody.innerHTML = shownEras
      .map(
        (era) =>
          '<tr class="era-sep"><td colspan="6">' +
          esc(era.title) +
          (era.subtitle ? "<small>" + esc(era.subtitle) + "</small>" : "") +
          "</td></tr>" +
          renderLeverRows(era.items || []),
      )
      .join("");
  }

  const shownCount =
    historyStage === 0
      ? currentList.length
      : leverEras
          .slice(0, historyStage)
          .reduce((s, e) => s + ((e.items && e.items.length) || 0), 0);

  if (leversStatus) {
    leversStatus.innerHTML =
      esc(
        historyStage === 0
          ? "Showing top " +
              currentList.length +
              " of " +
              levers.length +
              " recent breakthroughs · " +
              totalMilestones +
              " total since v1"
          : "Showing " +
              shownCount +
              " of " +
              totalMilestones +
              " milestones (" +
              historyStage +
              "/" +
              leverEras.length +
              " eras)",
      ) +
      ' · <a class="inline-link" href="' +
      esc(KERNEL_REPO_URL) +
      '" target="_blank" rel="noopener noreferrer">View commits on GitHub ↗</a>';
  }

  if (leversFooter && leverEras.length) {
    const hasMore = historyStage < leverEras.length;
    const nextEra = hasMore ? leverEras[historyStage] : null;
    const nextLabel =
      historyStage === 0
        ? "Explore full timeline back to v1"
        : nextEra
          ? "Show older era (+" +
            (nextEra.items ? nextEra.items.length : 0) +
            " · " +
            nextEra.title.split("·")[0].trim() +
            ")"
          : "";

    leversFooter.innerHTML =
      '<span class="muted">' +
      esc(
        historyStage === 0
          ? "Latest highlights shown — expand for full campaign history or browse source commits on GitHub."
          : hasMore
            ? "Step back progressively from C27-r10-GPU / C27-r7-CPU W14 through C25 → v10 → v1."
            : "Full kernel improvement timeline displayed back to v1.",
      ) +
      "</span>" +
      '<div class="levers-footer-actions">' +
        (historyStage === 0 && !showAllCurrentLevers && levers.length > DEFAULT_HEADLINE_LEVERS
          ? '<button type="button" class="ghost-btn accent" data-levers-all-current>Show all ' +
            levers.length +
            " recent breakthroughs</button>"
          : "") +
        (hasMore
          ? '<button type="button" class="ghost-btn' +
            (historyStage > 0 || showAllCurrentLevers ? " accent" : "") +
            '" data-history-more>' +
            esc(nextLabel) +
            "</button>" +
            (historyStage < leverEras.length - 1
              ? '<button type="button" class="ghost-btn" data-history-all>Show all ' +
                totalMilestones +
                " (back to v1)</button>"
              : "")
          : "") +
        (historyStage > 0 || showAllCurrentLevers
          ? '<button type="button" class="ghost-btn" data-history-reset>Collapse to top ' +
            DEFAULT_HEADLINE_LEVERS +
            "</button>"
          : "") +
        '<a class="ghost-btn" href="' +
        esc(KERNEL_REPO_URL) +
        '" target="_blank" rel="noopener noreferrer">Kernel GitHub ↗</a>' +
      "</div>";
  }
}

function legacyStudyFor(row) {
  if (!row.legacy_catalog_id) return null;
  const rec = recordById(row.legacy_catalog_id);
  if (!rec) return null;
  if (Array.isArray(rec.study) && rec.study.length) return { kind: "heatmap", rec };
  if (Array.isArray(rec.matrix) && rec.matrix.length) return { kind: "table", rec };
  return null;
}

function renderCtxNpMatrix(row) {
  const m = row.ctx_np_matrix;
  if (!m || !Array.isArray(m.rows) || !m.rows.length) {
    return "";
  }
  const nums = [];
  let measuredCount = 0;
  let queuedCount = 0;
  m.rows.forEach((r) =>
    (r.cells || []).forEach((c) => {
      if (typeof c.num === "number" && Number.isFinite(c.num) && c.num > 0) {
        nums.push(c.num);
        measuredCount++;
      } else if (c.queued) {
        queuedCount++;
      }
    }),
  );
  const maxNum = Math.max(...nums, 1);

  const head =
    "<tr><th>" +
    esc(m.row_axis || "np") +
    " \\ " +
    esc(m.col_axis || "Context") +
    "</th>" +
    (m.columns || []).map((c) => "<th>" + esc(c) + "</th>").join("") +
    "</tr>";

  const body = m.rows
    .map((r) => {
      const tds = (r.cells || [])
        .map((c) => {
          const hasNum = typeof c.num === "number" && Number.isFinite(c.num) && c.num > 0;
          const style = hasNum
            ? ' style="background:rgba(166,139,250,' +
              (0.11 + 0.44 * (c.num / maxNum)).toFixed(2) +
              ')"'
            : "";
          let inner = "";
          if (matrixTrack === "production") {
            inner = '<span class="cell-cand" style="color:#eeeff5">' + esc(c.v10 || "—") + "</span>";
          } else if (matrixTrack === "champion") {
            inner = '<span class="cell-cand">' + esc(c.candidate || "—") + "</span>";
          } else {
            inner =
              '<span class="cell-cand">Cand: ' +
              esc(c.candidate || "—") +
              "</span>" +
              '<span class="cell-v10">v10: ' +
              esc(c.v10 || "—") +
              "</span>";
          }
          if (c.sub) {
            inner += '<span class="cell-sub">' + esc(c.sub) + "</span>";
          }
          const cellCls = hasNum
            ? "ctxnp-cell"
            : c.queued
              ? "ctxnp-cell unmeasured queued"
              : "ctxnp-cell unmeasured";
          return '<td class="' + cellCls + '"' + style + ">" + inner + "</td>";
        })
        .join("");
      return "<tr><th>" + esc(r.row) + "</th>" + tds + "</tr>";
    })
    .join("");

  return (
    '<div class="controls">' +
      "<div><strong>" +
      esc(m.row_axis || "Concurrency") +
      " × " +
      esc(m.col_axis || "Context") +
      '</strong><div class="muted">' +
      esc(m.metric_note || "") +
      "</div>" +
      (queuedCount > 0
        ? '<span class="matrix-cov">' +
          measuredCount +
          " measured · " +
          queuedCount +
          " cells queued for collection (incl. d64k &amp; d128k)</span>"
        : "") +
      "</div>" +
      '<div class="segments" aria-label="Popup matrix track">' +
        '<button data-mtrack="both" class="' +
        (matrixTrack === "both" ? "active" : "") +
        '">Both (v10 + Cand)</button>' +
        '<button data-mtrack="champion" class="' +
        (matrixTrack === "champion" ? "active" : "") +
        '">' +
        esc(
          (catalog && catalog.tracks && catalog.tracks.champion && catalog.tracks.champion.short_label) ||
            "Champion",
        ) +
        " only</button>" +
        '<button data-mtrack="production" class="' +
        (matrixTrack === "production" ? "active" : "") +
        '">Frozen v10 only</button>' +
      "</div>" +
    "</div>" +
    '<div class="table-scroll"><table class="ctxnp-heatmap"><thead>' +
    head +
    "</thead><tbody>" +
    body +
    "</tbody></table></div>"
  );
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
      '<div class="bar-row"><span>' +
      esc(
        (catalog && catalog.tracks && catalog.tracks.champion && catalog.tracks.champion.short_label) ||
          "C27-r10 / W14 Candidate",
      ) +
      '</span><div class="bar-track"><div class="bar cand" style="width:' +
      ((b / top) * 100).toFixed(1) +
      '%"></div></div><strong style="color:var(--mint)">' +
      esc(row.candidate_display) +
      "</strong></div>" +
    "</div>"
  );
}

function renderPromptBreakdown(row) {
  const list = row && Array.isArray(row.prompt_breakdown) ? row.prompt_breakdown : [];
  if (!list.length) return "";
  const trs = list
    .map(
      (item) =>
        "<tr>" +
          "<td><strong>" + esc(item.regime) + "</strong></td>" +
          "<td>" + esc(item.setting) + "</td>" +
          '<td class="pb-speed">' + esc(item.speed) + "</td>" +
          "<td>" + esc(item.notes) + "</td>" +
        "</tr>",
    )
    .join("");
  return (
    '<div class="pb-block">' +
      "<h3>Performance by prompt &amp; context regime</h3>" +
      '<div class="table-scroll"><table class="data-table prompt-breakdown-table">' +
        "<thead><tr><th>Prompt / Context Regime</th><th>Configuration</th><th>Measured Speed</th><th>Notes</th></tr></thead>" +
        "<tbody>" +
        trs +
        "</tbody></table></div>" +
    "</div>"
  );
}

function renderBandwidthStrip(row) {
  const bp = row && row.bandwidth_profile;
  if (!bp) return "";
  return (
    '<div class="bw-strip">' +
      '<div class="bw-strip-head">' +
        '<span class="eyebrow">ROOFLINE &amp; EFFECTIVE BANDWIDTH PROFILE</span>' +
        (bp.roofline_pct ? '<span class="muted">' + esc(bp.roofline_pct) + "</span>" : "") +
      "</div>" +
      '<div class="bw-stat-grid">' +
        '<div class="bw-stat"><span>Active Bytes / Token</span><strong>' +
        esc(bp.active_bytes || "—") +
        "</strong></div>" +
        '<div class="bw-stat"><span>Realized Streaming BW</span><strong class="mint">' +
        esc(bp.realized_bw || "—") +
        "</strong></div>" +
        '<div class="bw-stat"><span>Speculative Apparent BW</span><strong class="accent">' +
        esc(bp.apparent_bw || "—") +
        "</strong></div>" +
      "</div>" +
      (bp.takeaway ? '<p class="bw-takeaway">' + esc(bp.takeaway) + "</p>" : "") +
    "</div>"
  );
}

function openModelPopup(modelId) {
  selected = rows.find((r) => r.id === modelId);
  if (!selected) return;
  tab = "matrix";
  renderDetail();
  dialog.showModal();
}

function renderDetail() {
  if (!selected) return;
  const legacy = legacyStudyFor(selected);
  const tabsList = [
    ["matrix", "ctx × np Matrix"],
    ...(legacy ? [["legacy", "Historical v10 KV Study"]] : []),
    ["notes", "Methodology & Notes"],
  ];
  if (!tabsList.some(([id]) => id === tab)) tab = "matrix";

  let panelHtml = "";
  if (tab === "matrix") {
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
      renderPromptBreakdown(selected) +
      renderBandwidthStrip(selected) +
      renderCtxNpMatrix(selected) +
      renderCompareBars(selected) +
      "<h3>Key configurations summary</h3>" +
      '<div class="table-scroll"><table class="data-table performance-grid">' +
        "<thead><tr><th>Configuration / Context Cell</th><th>Frozen Production v10</th><th>" +
        esc(
          (catalog && catalog.tracks && catalog.tracks.champion && catalog.tracks.champion.short_label) ||
            "C27-r10 / W14 Candidate",
        ) +
        "</th></tr></thead>" +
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
      "<h3>Measurement discipline &amp; kernel source</h3>" +
      "<p>" +
      esc((catalog && catalog.prompt_sensitivity_note) || "") +
      "</p>" +
      '<details class="detail-accordion">' +
        "<summary>Detailed verification receipts &amp; wave log</summary>" +
        '<p class="note">' +
        esc(selected.notes || selected.public_summary) +
        "</p>" +
      "</details>" +
      facts([
        ["Production kernel", (catalog.tracks && catalog.tracks.production ? catalog.tracks.production.tag + " (" + catalog.tracks.production.commit + ")" : "v10")],
        ["Champion candidate", (catalog.tracks && catalog.tracks.champion ? catalog.tracks.champion.short_label + " (" + catalog.tracks.champion.tip_commit + ")" : "C27-r10 / W14")],
        ["Hardware era", (catalog.era && catalog.era.label) || "E22 DDR5-5600"],
        ["Kernel source", "github.com/pestopoppa/llama.cpp"],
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
      ' · <a class="inline-link" href="' +
      esc(KERNEL_REPO_URL) +
      '" target="_blank" rel="noopener noreferrer">Kernel GitHub ↗</a>' +
      "</div>" +
      (selected.public_summary
        ? '<details class="detail-accordion compact"><summary>Detailed model summary</summary><p>' +
          esc(selected.public_summary) +
          "</p></details>"
        : "") +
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

  if (event.target.closest("[data-levers-all-current]")) {
    showAllCurrentLevers = true;
    renderLevers();
    return;
  }

  if (event.target.closest("[data-history-more]")) {
    if (historyStage < leverEras.length) historyStage += 1;
    renderLevers();
    return;
  }

  if (event.target.closest("[data-history-all]")) {
    historyStage = leverEras.length;
    renderLevers();
    return;
  }

  if (event.target.closest("[data-history-reset]")) {
    showAllCurrentLevers = false;
    historyStage = 0;
    renderLevers();
    return;
  }

  const modelBtn = event.target.closest("[data-model]");
  if (modelBtn) {
    openModelPopup(modelBtn.dataset.model);
    return;
  }

  const cardEl = event.target.closest("[data-card-model]");
  if (cardEl && !event.target.closest("a")) {
    openModelPopup(cardEl.dataset.cardModel);
    return;
  }

  const mtrackBtn = event.target.closest("[data-mtrack]");
  if (mtrackBtn) {
    matrixTrack = mtrackBtn.dataset.mtrack;
    renderDetail();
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

document.addEventListener("keydown", (event) => {
  if (event.key !== "Enter" && event.key !== " ") return;
  const cardEl =
    event.target &&
    event.target.matches &&
    event.target.matches("[data-card-model]")
      ? event.target
      : null;
  if (cardEl) {
    event.preventDefault();
    openModelPopup(cardEl.dataset.cardModel);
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
    leverEras = Array.isArray(data.lever_history_eras) ? data.lever_history_eras : [];
    cudaFootnotes = Array.isArray(data.cuda_reference_footnotes)
      ? data.cuda_reference_footnotes
      : [];
    footnoteById = new Map(cudaFootnotes.map((fn) => [fn.id, fn]));
    renderEnvelope();
    renderCatalog();
    renderLevers();
    renderCudaRefs();
  })
  .catch(() => {
    grid.innerHTML =
      '<div class="empty">Unable to load benchmark catalog (data/catalog.json).</div>';
  });

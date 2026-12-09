/* EPYC shared dashboard nav & interactive shell — RTG-47 + 2026-11-30 standardization.
 *
 * THE ONE cross-dashboard nav, quick-switcher (Cmd/Ctrl+K), live health drawer,
 * and shared sortable-table helper. Links come from ONE machine-readable registry
 * (`dashboard/registry.json`), inlined ahead of this file by `server.nav_asset()`
 * as `window.__EPYC_DASHBOARDS`.
 *
 * DEPENDENCY-FREE AND HOST-AGNOSTIC. Guards all DOM/fetch APIs so minimal Node
 * DOM mocks used in unit tests execute cleanly.
 */
window.epycFreshClass = function (v) {
  var t = window.__EPYC_FRESH_ALIASES || {};
  if (typeof v !== "string") return null;
  var k = v.trim().toLowerCase();
  return Object.prototype.hasOwnProperty.call(t, k) ? t[k] : null;
};

/* Shared client-side table sorter: click any <th> inside <thead> to sort rows. */
window.epycEnhanceTables = function (root) {
  if (typeof document === "undefined" || !document.querySelectorAll) return;
  var scope = root || document;
  var tables = scope.querySelectorAll("table");
  for (var t = 0; t < tables.length; t++) {
    var tbl = tables[t];
    if (tbl.getAttribute("data-epyc-sortable") === "1" || tbl.getAttribute("data-no-sort") === "1") continue;
    var thead = tbl.querySelector("thead");
    var tbody = tbl.querySelector("tbody");
    if (!thead || !tbody) continue;
    var ths = thead.querySelectorAll("th");
    if (!ths.length) continue;
    tbl.setAttribute("data-epyc-sortable", "1");
    for (var i = 0; i < ths.length; i++) {
      (function (th, colIdx) {
        th.classList.add("epyc-sort-th");
        th.title = (th.title ? th.title + " · " : "") + "Click to sort";
        th.addEventListener("click", function () {
          var dir = th.getAttribute("data-sort-dir") === "asc" ? "desc" : "asc";
          for (var j = 0; j < ths.length; j++) ths[j].removeAttribute("data-sort-dir");
          th.setAttribute("data-sort-dir", dir);
          var rows = Array.prototype.slice.call(tbody.querySelectorAll("tr"));
          rows.sort(function (a, b) {
            var ca = a.children[colIdx];
            var cb = b.children[colIdx];
            var ta = ca ? (ca.textContent || "").trim() : "";
            var tb = cb ? (cb.textContent || "").trim() : "";
            var na = parseFloat(ta.replace(/[^0-9eE.+-]/g, ""));
            var nb = parseFloat(tb.replace(/[^0-9eE.+-]/g, ""));
            var cmp;
            if (!isNaN(na) && !isNaN(nb) && /^[+-]?\d/.test(ta) && /^[+-]?\d/.test(tb)) {
              cmp = na - nb;
            } else {
              cmp = ta.localeCompare(tb, undefined, { numeric: true, sensitivity: "base" });
            }
            return dir === "asc" ? cmp : -cmp;
          });
          var frag = document.createDocumentFragment();
          for (var r = 0; r < rows.length; r++) frag.appendChild(rows[r]);
          tbody.appendChild(frag);
        });
      })(ths[i], i);
    }
  }
};

(function () {
  "use strict";

  var NAV_ID = "epyc-nav";
  var STYLE_ID = "epyc-nav-style";
  var PRIMARY_IDS = {
    "handoffs": true,
    "machine": true,
    "autopilot": true,
    "autokernel-loop": true
  };
  var MAX_CHIP = 12;
  var warned = false;
  var healthCache = null;

  function warnOnce(msg) {
    if (warned) return;
    warned = true;
    try { console.warn("[epyc-nav] " + msg); } catch (e) { /* no console */ }
  }

  function currentPort() {
    if (location.port) return String(location.port);
    return location.protocol === "https:" ? "443" : "80";
  }

  function normPath(p) {
    var s = String(p == null ? "" : p).replace(/\/+$/, "");
    return s === "" ? "/" : s;
  }

  function fmtAge(sec) {
    if (typeof sec !== "number" || !isFinite(sec)) return "n/a";
    if (sec >= 86400) return (sec / 86400).toFixed(1) + "d";
    if (sec >= 3600) return (sec / 3600).toFixed(1) + "h";
    if (sec >= 60) return Math.round(sec / 60) + "m";
    return Math.round(sec) + "s";
  }

  function injectStyle() {
    if (document.getElementById(STYLE_ID)) return;
    var css = [
      /* Standardized full-width top navigation bar — identical pixel position on every page */
      ".epyc-nav{position:sticky;top:0;z-index:100;width:100%;min-height:42px;box-sizing:border-box;",
      "display:flex;flex-direction:row;flex-wrap:wrap;align-items:center;",
      "gap:6px;padding:6px 20px;margin:0;background:#090d12;border-bottom:1px solid var(--border,#30363d);",
      "font:12.5px/1.4 -apple-system,BlinkMacSystemFont,'Segoe UI',Inter,Roboto,sans-serif}",
      "body>header{top:42px !important}",
      ".epyc-nav-brand{font-weight:700;font-size:12.5px;letter-spacing:.04em;color:#e6edf3;",
      "margin-right:10px;white-space:nowrap;user-select:none}",
      ".epyc-nav-right{margin-left:auto;display:inline-flex;align-items:center;gap:6px}",
      ".epyc-nav .epyc-nav-link{display:inline-flex;align-items:center;gap:5px;",
      "font-size:12.5px;white-space:nowrap;text-decoration:none;padding:4px 9px;border-radius:6px;",
      "color:var(--muted,#9ca3af);border:1px solid transparent;transition:all .12s ease-in-out}",
      ".epyc-nav .epyc-nav-link:hover,.epyc-nav .epyc-nav-link:focus{",
      "color:var(--text,#e6edf3);background:rgba(255,255,255,.05);text-decoration:none}",
      ".epyc-nav .epyc-nav-link.active{color:var(--accent,#60a5fa);font-weight:650;",
      "background:rgba(96,165,250,.12);border-color:rgba(96,165,250,.35);",
      "border-bottom:1px solid rgba(96,165,250,.35);padding-bottom:4px}",
      ".epyc-nav .epyc-nav-chip{font-size:9.5px;letter-spacing:.04em;text-transform:uppercase;",
      "padding:0 5px;border-radius:8px;border:1px solid currentColor;",
      "color:var(--muted,#9ca3af);opacity:.8}",
      ".epyc-nav .epyc-nav-chip.chip-held,.epyc-nav .epyc-nav-chip.chip-quarantined{",
      "color:#f0883e;border-color:rgba(240,136,62,.5)}",
      /* More dropdown */
      ".epyc-nav-more{position:relative;display:inline-flex;align-items:center}",
      ".epyc-nav-btn{display:inline-flex;align-items:center;gap:5px;font:inherit;font-size:12px;",
      "padding:4px 9px;border-radius:6px;border:1px solid var(--border,#30363d);",
      "background:var(--panel,#161b22);color:var(--muted,#9ca3af);cursor:pointer;white-space:nowrap}",
      ".epyc-nav-btn:hover,.epyc-nav-btn.active{color:var(--text,#e6edf3);border-color:var(--accent,#60a5fa)}",
      ".epyc-nav-menu{display:none;position:absolute;top:calc(100% + 6px);right:0;min-width:210px;",
      "background:var(--panel,#161b22);border:1px solid var(--border,#30363d);border-radius:8px;",
      "padding:6px;box-shadow:0 12px 32px rgba(0,0,0,.55);z-index:200;flex-direction:column;gap:2px}",
      ".epyc-nav-more.open .epyc-nav-menu{display:flex}",
      ".epyc-nav-menu .epyc-nav-link{justify-content:space-between;width:100%;padding:6px 10px}",
      /* Health pill + Kbd */
      ".epyc-nav-sep{width:1px;height:16px;background:var(--border,#30363d);margin:0 2px}",
      ".epyc-health-dot{width:7px;height:7px;border-radius:50%;background:#6e7681;display:inline-block}",
      ".epyc-health-dot.ok{background:#34d399}.epyc-health-dot.warn{background:#f0883e}.epyc-health-dot.bad{background:#f85149}",
      ".epyc-kbd{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:10.5px;",
      "padding:1px 5px;border-radius:4px;border:1px solid var(--border,#30363d);color:var(--muted,#9ca3af)}",
      /* Quick-switcher & Health Drawer modal */
      ".epyc-overlay{position:fixed;inset:0;background:rgba(1,4,9,.72);backdrop-filter:blur(3px);",
      "z-index:999;display:none;align-items:flex-start;justify-content:center;padding:64px 16px}",
      ".epyc-overlay.open{display:flex}",
      ".epyc-modal{width:100%;max-width:620px;max-height:78vh;overflow:hidden;display:flex;flex-direction:column;",
      "background:var(--panel,#161b22);border:1px solid var(--border,#30363d);border-radius:10px;",
      "box-shadow:0 20px 60px rgba(0,0,0,.65);color:var(--text,#e6edf3);font:13.5px/1.45 system-ui,-apple-system,sans-serif}",
      ".epyc-modal-hdr{display:flex;align-items:center;gap:10px;padding:12px 14px;border-bottom:1px solid var(--border,#30363d)}",
      ".epyc-modal-hdr input{flex:1;background:#0d1117;color:var(--text,#e6edf3);border:1px solid var(--border,#30363d);",
      "border-radius:6px;padding:7px 10px;font:13.5px system-ui,sans-serif;outline:none}",
      ".epyc-modal-hdr input:focus{border-color:var(--accent,#60a5fa)}",
      ".epyc-modal-body{overflow-y:auto;padding:8px 10px 12px;display:flex;flex-direction:column;gap:4px}",
      ".epyc-cmd-row{display:flex;align-items:flex-start;justify-content:space-between;gap:12px;",
      "padding:8px 10px;border-radius:7px;text-decoration:none;color:var(--text,#e6edf3);border:1px solid transparent}",
      ".epyc-cmd-row:hover,.epyc-cmd-row.sel{background:rgba(96,165,250,.12);border-color:rgba(96,165,250,.35);text-decoration:none}",
      ".epyc-cmd-title{font-weight:600;font-size:13.5px}.epyc-cmd-blurb{font-size:11.5px;color:var(--muted,#9ca3af);margin-top:2px;",
      "display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}",
      ".epyc-hlth-row{display:grid;grid-template-columns:155px 76px 68px 1fr;gap:8px;align-items:center;",
      "padding:6px 8px;border-radius:6px;border-bottom:1px solid rgba(48,54,61,.5);font-size:12px}",
      ".epyc-hlth-tag{font-size:11px;font-weight:600;padding:1px 6px;border-radius:10px;text-align:center}",
      ".epyc-hlth-tag.fresh{background:rgba(52,211,153,.14);color:#34d399}",
      ".epyc-hlth-tag.aging{background:rgba(210,153,34,.16);color:#d29922}",
      ".epyc-hlth-tag.stale,.epyc-hlth-tag.missing{background:rgba(248,81,73,.16);color:#f85149}",
      /* Sortable table headers */
      "th.epyc-sort-th{cursor:pointer;user-select:none}",
      "th.epyc-sort-th:hover{color:var(--text,#e6edf3)}",
      "th.epyc-sort-th[data-sort-dir=asc]::after{content:' ▲';font-size:10px;color:var(--accent,#60a5fa)}",
      "th.epyc-sort-th[data-sort-dir=desc]::after{content:' ▼';font-size:10px;color:var(--accent,#60a5fa)}"
    ].join("");
    var style = document.createElement("style");
    style.id = STYLE_ID;
    style.appendChild(document.createTextNode(css));
    (document.head || document.documentElement).appendChild(style);
  }

  function mount() {
    var host = document.getElementById(NAV_ID);
    if (host) {
      /* Promote #epyc-nav to the very top of <body> so its position is 100% identical on every page. */
      if (document.body && typeof document.body.insertBefore === "function" && host.parentNode !== document.body) {
        document.body.insertBefore(host, document.body.firstChild);
      }
      return host;
    }
    if (!document.body) return null;
    host = document.createElement("nav");
    host.id = NAV_ID;
    document.body.insertBefore(host, document.body.firstChild);
    return host;
  }

  function makeLink(e, port, here) {
    var a = document.createElement("a");
    a.className = "epyc-nav-link";
    var isExt = (typeof e.external_url === "string" && /^https?:\/\//.test(e.external_url));
    if (isExt) {
      a.href = e.external_url;
      a.target = "_blank";
      a.rel = "noopener noreferrer";
      a.textContent = String(e.title == null ? e.id : e.title) + " ↗";
    } else {
      a.href = location.protocol + "//" + location.hostname + ":" + e.port + e.path;
      a.textContent = String(e.title == null ? e.id : e.title);
    }
    if (e.blurb) a.title = String(e.blurb);
    var isActive = !isExt && (String(e.port) === port && normPath(e.path) === here);
    if (isActive) {
      a.className = "epyc-nav-link active";
      a.setAttribute("aria-current", "page");
    }
    var chipText = (typeof e.chip === "string" && e.chip.trim())
      ? e.chip.trim().slice(0, MAX_CHIP)
      : "";
    if (chipText) {
      var chip = document.createElement("span");
      chip.className = "epyc-nav-chip chip-" + chipText.toLowerCase().replace(/[^a-z0-9_-]/g, "");
      chip.textContent = chipText;
      a.appendChild(chip);
    }
    return { el: a, active: isActive };
  }

  function setupOverlays(list) {
    if (!document.body || typeof document.body.appendChild !== "function" || typeof document.addEventListener !== "function") return null;

    var cmdOverlay = document.createElement("div");
    cmdOverlay.className = "epyc-overlay";
    cmdOverlay.id = "epyc-cmd-overlay";
    cmdOverlay.innerHTML =
      '<div class="epyc-modal" role="dialog" aria-label="Jump to dashboard">' +
        '<div class="epyc-modal-hdr">' +
          '<input id="epyc-cmd-input" type="search" placeholder="Jump to dashboard… (type to filter, Esc to close)" autocomplete="off">' +
          '<span class="epyc-kbd">Esc</span>' +
        '</div>' +
        '<div class="epyc-modal-body" id="epyc-cmd-list"></div>' +
      '</div>';
    document.body.appendChild(cmdOverlay);

    var hlthOverlay = document.createElement("div");
    hlthOverlay.className = "epyc-overlay";
    hlthOverlay.id = "epyc-hlth-overlay";
    hlthOverlay.innerHTML =
      '<div class="epyc-modal" role="dialog" aria-label="Panel health and staleness">' +
        '<div class="epyc-modal-hdr">' +
          '<strong style="font-size:14px">Panel Health &amp; Staleness</strong>' +
          '<input id="epyc-hlth-filter" type="search" placeholder="Filter panels…" autocomplete="off" style="max-width:240px;margin-left:auto">' +
          '<button type="button" class="epyc-nav-btn" id="epyc-hlth-close">Close</button>' +
        '</div>' +
        '<div class="epyc-modal-body" id="epyc-hlth-list"><div style="padding:12px;color:#9ca3af">Loading /api/health…</div></div>' +
      '</div>';
    document.body.appendChild(hlthOverlay);

    var cmdInput = cmdOverlay.querySelector("#epyc-cmd-input");
    var cmdList = cmdOverlay.querySelector("#epyc-cmd-list");
    var hlthFilter = hlthOverlay.querySelector("#epyc-hlth-filter");
    var hlthList = hlthOverlay.querySelector("#epyc-hlth-list");

    function renderCmd(q) {
      q = (q || "").trim().toLowerCase();
      cmdList.innerHTML = "";
      for (var i = 0; i < list.length; i++) {
        var e = list[i];
        if (!e || !e.path) continue;
        var hay = ((e.title || "") + " " + (e.id || "") + " " + (e.blurb || "")).toLowerCase();
        if (q && hay.indexOf(q) === -1) continue;
        var a = document.createElement("a");
        a.className = "epyc-cmd-row";
        var isExt = (typeof e.external_url === "string" && /^https?:\/\//.test(e.external_url));
        if (isExt) {
          a.href = e.external_url;
          a.target = "_blank";
          a.rel = "noopener noreferrer";
        } else {
          a.href = location.protocol + "//" + location.hostname + ":" + e.port + e.path;
        }
        a.innerHTML =
          '<div><div class="epyc-cmd-title">' + String(e.title || e.id) + (isExt ? ' ↗' : '') +
          (e.chip ? ' <span class="epyc-nav-chip">' + String(e.chip) + '</span>' : '') +
          '</div><div class="epyc-cmd-blurb">' + String(e.blurb || "") + '</div></div>' +
          '<span class="epyc-kbd">' + String(isExt ? e.external_url.replace(/^https?:\/\//, "").replace(/\/$/, "") : e.path) + '</span>';
        cmdList.appendChild(a);
      }
      if (!cmdList.children.length) {
        cmdList.innerHTML = '<div style="padding:12px;color:#9ca3af">No matching dashboards.</div>';
      }
    }

    function renderHealth(data, q) {
      q = (q || "").trim().toLowerCase();
      hlthList.innerHTML = "";
      if (!data || !data.panels) {
        hlthList.innerHTML = '<div style="padding:12px;color:#f85149">Unable to load /api/health.</div>';
        return;
      }
      var names = Object.keys(data.panels);
      var rank = { missing: 0, stale: 1, aging: 2, fresh: 3 };
      names.sort(function (a, b) {
        var pa = data.panels[a], pb = data.panels[b];
        var ra = rank[pa.staleness_class] != null ? rank[pa.staleness_class] : 2;
        var rb = rank[pb.staleness_class] != null ? rank[pb.staleness_class] : 2;
        if (ra !== rb) return ra - rb;
        return a.localeCompare(b);
      });
      for (var i = 0; i < names.length; i++) {
        var n = names[i];
        var p = data.panels[n];
        if (q && (n + " " + (p.staleness_class || "") + " " + (p.producer_repo || "")).toLowerCase().indexOf(q) === -1) continue;
        var row = document.createElement("div");
        row.className = "epyc-hlth-row";
        var sc = p.staleness_class || "unknown";
        row.innerHTML =
          '<strong>' + n + '</strong>' +
          '<span class="epyc-hlth-tag ' + sc + '">' + sc + '</span>' +
          '<span style="color:#9ca3af">' + fmtAge(p.age_s) + '</span>' +
          '<span style="color:#9ca3af;overflow:hidden;text-overflow:ellipsis;white-space:nowrap" title="' +
            String(p.producer || "").replace(/"/g, "&quot;") + '">' +
            String(p.producer_repo || "") + (p.route ? " · " + p.route : "") + '</span>';
        hlthList.appendChild(row);
      }
    }

    function openCmd() {
      hlthOverlay.classList.remove("open");
      cmdOverlay.classList.add("open");
      cmdInput.value = "";
      renderCmd("");
      setTimeout(function () { cmdInput.focus(); }, 10);
    }
    function openHealth() {
      cmdOverlay.classList.remove("open");
      hlthOverlay.classList.add("open");
      hlthFilter.value = "";
      if (healthCache) renderHealth(healthCache, "");
      if (typeof fetch === "function") {
        fetch("/api/health").then(function (r) { return r.json(); }).then(function (d) {
          healthCache = d;
          renderHealth(d, hlthFilter.value);
        }).catch(function () { renderHealth(null, ""); });
      }
    }
    function closeAll() {
      cmdOverlay.classList.remove("open");
      hlthOverlay.classList.remove("open");
    }

    cmdInput.addEventListener("input", function () { renderCmd(cmdInput.value); });
    hlthFilter.addEventListener("input", function () { renderHealth(healthCache, hlthFilter.value); });
    hlthOverlay.querySelector("#epyc-hlth-close").addEventListener("click", closeAll);
    cmdOverlay.addEventListener("click", function (ev) { if (ev.target === cmdOverlay) closeAll(); });
    hlthOverlay.addEventListener("click", function (ev) { if (ev.target === hlthOverlay) closeAll(); });
    document.addEventListener("keydown", function (ev) {
      if ((ev.metaKey || ev.ctrlKey) && (ev.key === "k" || ev.key === "K")) {
        ev.preventDefault();
        if (cmdOverlay.classList.contains("open")) closeAll(); else openCmd();
      } else if (ev.key === "Escape") {
        closeAll();
      }
    });
    return { openCmd: openCmd, openHealth: openHealth };
  }

  function render() {
    var list = window.__EPYC_DASHBOARDS;
    if (!Array.isArray(list) || list.length === 0) {
      warnOnce("no dashboard registry on this page (window.__EPYC_DASHBOARDS is " +
               (Array.isArray(list) ? "empty" : "absent") + ") — nav not rendered. " +
               "See /api/dashboards for why.");
      return;
    }
    var host = mount();
    if (!host) {
      warnOnce("no #" + NAV_ID + " element and no <body> to create one in — " +
               "nav not rendered.");
      return;
    }
    injectStyle();
    host.classList.add("epyc-nav");

    var port = currentPort();
    var here = normPath(location.pathname);
    var frag = document.createDocumentFragment();
    var brand = document.createElement("span");
    brand.className = "epyc-nav-brand";
    brand.textContent = "EPYC";
    frag.appendChild(brand);

    var secondary = [];
    var secondaryActiveTitle = null;
    var rendered = 0;

    for (var i = 0; i < list.length; i++) {
      var e = list[i];
      if (!e || typeof e !== "object" || !e.path || e.port == null) continue;
      var built = makeLink(e, port, here);
      rendered++;
      if (PRIMARY_IDS[e.id]) {
        frag.appendChild(built.el);
      } else {
        secondary.push(built.el);
        if (built.active) secondaryActiveTitle = String(e.title == null ? e.id : e.title);
      }
    }
    if (!rendered) {
      warnOnce("dashboard registry carries no usable entries (each needs a port " +
               "and a path) — nav not rendered.");
      return;
    }

    if (secondary.length) {
      var moreWrap = document.createElement("div");
      moreWrap.className = "epyc-nav-more";
      var moreBtn = document.createElement("button");
      moreBtn.type = "button";
      moreBtn.className = "epyc-nav-btn" + (secondaryActiveTitle ? " active" : "");
      moreBtn.textContent = (secondaryActiveTitle ? secondaryActiveTitle + " ▾" : "More ▾");
      var menu = document.createElement("div");
      menu.className = "epyc-nav-menu";
      for (var s = 0; s < secondary.length; s++) menu.appendChild(secondary[s]);
      moreWrap.appendChild(moreBtn);
      moreWrap.appendChild(menu);
      if (typeof moreBtn.addEventListener === "function") {
        moreBtn.addEventListener("click", function (ev) {
          ev.stopPropagation();
          moreWrap.classList.toggle("open");
        });
        if (typeof document.addEventListener === "function") {
          document.addEventListener("click", function () { moreWrap.classList.remove("open"); });
        }
      }
      frag.appendChild(moreWrap);
    }

    var overlays = setupOverlays(list);
    if (overlays) {
      var rightWrap = document.createElement("div");
      rightWrap.className = "epyc-nav-right";

      var hlthBtn = document.createElement("button");
      hlthBtn.type = "button";
      hlthBtn.className = "epyc-nav-btn";
      hlthBtn.title = "Inspect all panel health and staleness (/api/health)";
      hlthBtn.innerHTML = '<span class="epyc-health-dot" id="epyc-hlth-dot"></span><span id="epyc-hlth-txt">health</span>';
      hlthBtn.addEventListener("click", overlays.openHealth);
      rightWrap.appendChild(hlthBtn);

      var cmdBtn = document.createElement("button");
      cmdBtn.type = "button";
      cmdBtn.className = "epyc-nav-btn";
      cmdBtn.title = "Quick-jump to any dashboard (Cmd/Ctrl+K)";
      cmdBtn.innerHTML = '<span class="epyc-kbd">⌘K</span>';
      cmdBtn.addEventListener("click", overlays.openCmd);
      rightWrap.appendChild(cmdBtn);
      frag.appendChild(rightWrap);

      if (typeof fetch === "function") {
        fetch("/api/health").then(function (r) { return r.json(); }).then(function (d) {
          healthCache = d;
          var dot = document.getElementById("epyc-hlth-dot");
          var txt = document.getElementById("epyc-hlth-txt");
          if (!dot || !txt || !d || !d.panels) return;
          var stale = 0, total = 0;
          var keys = Object.keys(d.panels);
          for (var k = 0; k < keys.length; k++) {
            total++;
            var sc = d.panels[keys[k]].staleness_class;
            if (sc === "stale" || sc === "missing") stale++;
          }
          if (stale === 0) {
            dot.className = "epyc-health-dot ok";
            txt.textContent = total + " fresh";
          } else {
            dot.className = "epyc-health-dot warn";
            txt.textContent = (total - stale) + "/" + total + " fresh";
          }
        }).catch(function () { /* keep neutral pill */ });
      }
    }

    host.textContent = "";
    host.appendChild(frag);
    if (typeof window.epycEnhanceTables === "function") {
      setTimeout(function () { window.epycEnhanceTables(); }, 300);
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", render);
  } else {
    render();
  }
})();

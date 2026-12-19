const form = document.getElementById("run-form");
const fileInput = document.getElementById("csv-file");
const relationsFileInput = document.getElementById("relations-file");
const runButton = document.getElementById("run-btn");
const statusEl = document.getElementById("status");
const resultsEl = document.getElementById("results");
const summaryEl = document.getElementById("summary");
const treeContainer = document.getElementById("tree-container");
const treeTitle = document.getElementById("tree-title");
const historyCard = document.getElementById("history-card");
const historyBody = document.querySelector("#history-table tbody");
const downloadButton = document.getElementById("download-json");
const rootSelect = document.getElementById("root-select");
const treeViewSelect = document.getElementById("tree-view");
const parsimonyInfo = document.getElementById("parsimony-info");
const branchTable = document.getElementById("branch-table");
const searchDetails = document.getElementById("search-details");
const searchInfo = document.getElementById("search-info");
const tabButtons = Array.from(document.querySelectorAll(".tab-button"));
const tabPanels = Array.from(document.querySelectorAll(".tab-panel"));
const logsContent = document.getElementById("logs-content");
const timelineContainer = document.getElementById("timeline-container");
const timelineToggle = document.getElementById("timeline-toggle");
const timelineRestart = document.getElementById("timeline-restart");
const timelineCaption = document.getElementById("timeline-caption");

let lastPayload = null;
let lastCsvText = "";
let lastRelationsText = "";
let baseTrees = { best: null, consensus: null };
let currentView = "best";
let currentBaseTree = null;
let timelineFrames = [];
let timelineIndex = 0;
let timelineTimer = null;
let timelinePlaying = false;
const TIMELINE_INTERVAL_MS = 5000;

function valueOf(id) {
  return document.getElementById(id).value;
}

function numberOrUndefined(id) {
  const raw = valueOf(id).trim();
  if (raw === "") return undefined;
  return Number(raw);
}

function buildOptions() {
  const nums = {};
  for (const id of [
    "embed_dim", "seed", "geometry_feature_dim", "ctmc_sigma", "ou_alpha",
    "max_state_combinations", "initial_branch_length", "branch_sigma",
    "branch_prior_sd", "mcmc_steps", "mcmc_burnin", "mcmc_temps",
    "mcmc_temp_min", "mcmc_swap_every", "mcmc_sample_every",
    "mcmc_nni_prob", "mcmc_spr_prob", "ml_restarts", "ml_iterations",
    "ml_temperature_start", "ml_temperature_end", "ml_branch_sweeps",
    "bootstrap_replicates", "bootstrap_restarts", "bootstrap_iterations",
    "min_shared", "min_pair_shared", "lam", "max_rounds",
    "missing_penalty", "min_overlap",
  ]) {
    const value = numberOrUndefined(id);
    if (value !== undefined) nums[id] = value;
  }
  return {
    ...nums,
    model: valueOf("model"),
    search: valueOf("search"),
    default_relation: valueOf("default_relation"),
    geometry_norm_policy: valueOf("geometry_norm_policy"),
    use_default_relations: document.getElementById("use_default_relations").checked,
    ctmc_kernel: valueOf("ctmc_kernel"),
    polymorphism: valueOf("polymorphism"),
    mask_policy: valueOf("mask_policy"),
    fusion: valueOf("fusion"),
    ordinal_reducer: valueOf("ordinal_reducer"),
    ordinal_scorer: valueOf("ordinal_scorer"),
    backend: valueOf("backend"),
    pair_storage: valueOf("pair_storage"),
    missing_policy: valueOf("missing_policy"),
    overlap_mode: valueOf("overlap_mode"),
  };
}

function updateOptionVisibility() {
  const model = valueOf("model");
  const search = valueOf("search");
  document.getElementById("fusion-options").hidden = model !== "fusion";
  document.getElementById("geometry-options").hidden = model === "fusion";
  document.getElementById("ctmc-options").hidden = model !== "ctmc";
  document.getElementById("continuous-options").hidden =
    !(model === "bm" || model === "ou");
  document.getElementById("search-options").hidden = model === "fusion";
  document.getElementById("mcmc-options").hidden = search !== "mcmc";
  document.getElementById("ml-options").hidden = search !== "ml";
}

function setStatus(text, isError = false) {
  statusEl.textContent = text;
  statusEl.classList.toggle("error", isError);
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function fmt(value, digits = 4) {
  if (value === null || value === undefined || Number.isNaN(Number(value))) return "—";
  return Number(value).toFixed(digits);
}

function labelOf(id, labels) {
  return labels[id] !== undefined ? labels[id] : `#${id}`;
}

function clone(value) {
  return JSON.parse(JSON.stringify(value));
}

function modelLabel(model) {
  if (model === "ctmc") return "A — CTMC";
  if (model === "bm") return "B — Brownian";
  if (model === "ou") return "B — OU";
  return "Fusão aglomerativa";
}

function searchLabel(search) {
  return search === "ml" ? "ML + annealing" : "MCMC + PT";
}

function renderSummary(payload) {
  const model = payload.model || "fusion";
  const stats = payload.result.stats || {};
  const input = payload.input || {};
  let items;
  if (model === "fusion") {
    items = [
      ["Espécies", `${input.n_species}`],
      ["Homólogos (H)", `${input.H}`],
      ["Embedding (e)", `${input.e}`],
      ["Rodadas", `${stats.rounds}`],
      ["Vivas", `${(payload.result.alive || []).length}`],
      ["Backend", `${stats.ordinal_backend || "—"}`],
      ["Polimorfismo", `${input.polymorphism || "—"}`],
      ["Stopped", `${payload.result.stopped || "—"}`],
    ];
  } else {
    items = [
      ["Espécies", `${input.n_species}`],
      ["Homólogos (H)", `${input.H}`],
      ["Embedding (e)", `${input.e}`],
      ["Caracteres usados", `${stats.n_characters}`],
      ["Modelo", modelLabel(model)],
      ["Busca", searchLabel(payload.search || stats.search)],
      ["Log-likelihood", fmt(stats.log_likelihood, 2)],
    ];
    const searchStats = stats.search_stats || {};
    if (searchStats.n_samples !== undefined) {
      items.push(["Amostras MCMC", `${searchStats.n_samples}`]);
    }
    if (searchStats.restarts !== undefined) {
      items.push(["Reinícios ML", `${searchStats.restarts}`]);
    }
    if (searchStats.bootstrap_replicates !== undefined) {
      items.push(["Bootstrap", `${searchStats.bootstrap_replicates}`]);
    }
  }
  if (payload.tree && payload.tree.parsimony_steps !== null &&
      payload.tree.parsimony_steps !== undefined) {
    items.push(["Passos (Fitch/Sankoff)", `${payload.tree.parsimony_steps}`]);
  }
  summaryEl.innerHTML = items
    .map(([k, v]) => `<div class="chip">${escapeHtml(k)}<strong>${escapeHtml(v)}</strong></div>`)
    .join("");
}

function renderTree(tree, labels, container = treeContainer) {
  container.innerHTML = "";
  if (!tree || !tree.nodes || !tree.nodes.length) {
    container.innerHTML = '<div class="tree-empty">Sem árvore para exibir.</div>';
    return;
  }
  const nodes = tree.nodes.map((node) => ({
    ...node,
    children: [...(node.children || [])],
    branch_labels: [...(node.branch_labels || [])],
  }));
  const byId = new Map(nodes.map((node) => [node.id, node]));
  const parentOf = new Map();
  for (const node of nodes) {
    for (const child of node.children) parentOf.set(child, node.id);
  }
  let leafIndex = 0;

  function layout(node) {
    if (!node) return 0;
    if (!node.children.length) {
      node.x = leafIndex++;
      node.height = 0;
      return 0;
    }
    const kids = node.children.map((id) => byId.get(id)).filter(Boolean);
    let maxChildHeight = 0;
    for (const child of kids) {
      maxChildHeight = Math.max(maxChildHeight, layout(child));
    }
    node.x = kids.reduce((sum, child) => sum + child.x, 0) / kids.length;
    node.height = maxChildHeight + 1;
    return node.height;
  }
  let maxHeight = 0;
  (tree.roots || []).forEach((id) => {
    const node = byId.get(id);
    if (node) maxHeight = Math.max(maxHeight, layout(node));
  });

  const xStep = 28;
  const yStep = 50;
  const marginLeft = 36;
  const marginTop = 30;
  const marginRight = 24;
  const marginBottom = 205;
  const width = marginLeft + Math.max(leafIndex, 1) * xStep + marginRight;
  const height = marginTop + maxHeight * yStep + marginBottom;
  const xOf = (node) => marginLeft + node.x * xStep + xStep / 2;
  const yOf = (node) => marginTop + (maxHeight - node.height) * yStep;

  const ns = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(ns, "svg");
  svg.setAttribute("class", "tree-svg");
  svg.setAttribute("width", `${width}`);
  svg.setAttribute("height", `${height}`);
  svg.setAttribute("viewBox", `0 0 ${width} ${height}`);

  function addLine(x1, y1, x2, y2) {
    const line = document.createElementNS(ns, "line");
    line.setAttribute("class", "tree-link");
    line.setAttribute("x1", x1);
    line.setAttribute("y1", y1);
    line.setAttribute("x2", x2);
    line.setAttribute("y2", y2);
    svg.appendChild(line);
  }

  for (const node of nodes) {
    if (!node.children.length) continue;
    const kids = node.children.map((id) => byId.get(id)).filter(Boolean);
    if (!kids.length) continue;
    const y = yOf(node);
    const xs = kids.map((child) => xOf(child));
    const minX = Math.min(...xs);
    const maxX = Math.max(...xs);
    addLine(minX, y, maxX, y);
    for (const child of kids) {
      addLine(xOf(child), y, xOf(child), yOf(child));
    }
  }

  for (const node of nodes) {
    if (!node.branch_labels.length) continue;
    const parentNode = byId.get(parentOf.get(node.id));
    if (!parentNode) continue;
    const x = xOf(node) + 6;
    const yMid = (yOf(parentNode) + yOf(node)) / 2;
    const visible = node.branch_labels.slice(0, 3);
    const hidden = node.branch_labels.length - visible.length;
    const lineCount = visible.length + (hidden > 0 ? 1 : 0);
    const yFor = (index) => yMid + (index - (lineCount - 1) / 2) * 10;
    visible.forEach((label, index) => {
      const text = document.createElementNS(ns, "text");
      text.setAttribute("x", x);
      text.setAttribute("y", yFor(index));
      text.setAttribute("class", "branch-label");
      text.textContent = `h${label.homologue}:${label.from}→${label.to}`;
      const title = document.createElementNS(ns, "title");
      title.textContent =
        `h${label.homologue}: ${label.from_phrase || label.from} → ` +
        `${label.to_phrase || label.to}`;
      text.appendChild(title);
      svg.appendChild(text);
    });
    if (hidden > 0) {
      const text = document.createElementNS(ns, "text");
      text.setAttribute("x", x);
      text.setAttribute("y", yFor(visible.length));
      text.setAttribute("class", "branch-label");
      text.textContent = `+${hidden}`;
      const title = document.createElementNS(ns, "title");
      title.textContent = node.branch_labels
        .slice(visible.length)
        .map(
          (label) =>
            `h${label.homologue}: ${label.from_phrase || label.from} → ` +
            `${label.to_phrase || label.to}`
        )
        .join("\n");
      text.appendChild(title);
      svg.appendChild(text);
    }
  }

  for (const node of nodes) {
    const circle = document.createElementNS(ns, "circle");
    const isLeaf = !node.children || !node.children.length;
    circle.setAttribute("cx", xOf(node));
    circle.setAttribute("cy", yOf(node));
    circle.setAttribute("r", isLeaf ? 3.4 : 4.8);
    circle.setAttribute("class", `tree-node${isLeaf ? " tree-leaf" : ""}`);
    const title = document.createElementNS(ns, "title");
    if (isLeaf) {
      title.textContent = labelOf(node.id, labels);
      if (node.branch_length !== null && node.branch_length !== undefined) {
        title.textContent += ` · ramo ${fmt(node.branch_length, 4)}`;
      }
    } else {
      const parts = [];
      if (node.branch_length !== null && node.branch_length !== undefined) {
        parts.push(`ramo ${fmt(node.branch_length, 4)}`);
      }
      if (node.support !== null && node.support !== undefined) {
        parts.push(`suporte ${fmt(node.support, 3)}`);
      }
      if (node.score !== null && node.score !== undefined) {
        parts.push(
          `rodada ${node.round} · score ${fmt(node.score)} ± ${fmt(node.score_std)}`
        );
      }
      parts.push(
        node.children.map((id) => labelOf(id, labels)).join(" / ")
      );
      title.textContent = parts.join(" · ");
    }
    circle.appendChild(title);
    svg.appendChild(circle);
  }

  for (const node of nodes) {
    if (node.children.length) continue;
    const x = xOf(node);
    const y = yOf(node) + 10;
    const text = document.createElementNS(ns, "text");
    text.setAttribute("x", x);
    text.setAttribute("y", y);
    text.setAttribute("class", "leaf-label");
    text.setAttribute("text-anchor", "end");
    text.setAttribute("transform", `rotate(-45 ${x} ${y})`);
    text.textContent = labelOf(node.id, labels);
    const title = document.createElementNS(ns, "title");
    title.textContent = labelOf(node.id, labels);
    text.appendChild(title);
    svg.appendChild(text);
  }

  for (const node of nodes) {
    if (!node.children.length) continue;
    if (node.support === null || node.support === undefined) continue;
    const text = document.createElementNS(ns, "text");
    text.setAttribute("x", xOf(node) + 6);
    text.setAttribute("y", yOf(node) - 7);
    text.setAttribute("class", "support-label");
    text.textContent = fmt(node.support, 2);
    const title = document.createElementNS(ns, "title");
    title.textContent = `suporte do clado: ${fmt(node.support, 4)}`;
    text.appendChild(title);
    svg.appendChild(text);
  }

  container.appendChild(svg);
}

function renderHistory(history, labels) {
  historyBody.innerHTML = "";
  for (const entry of history || []) {
    const tr = document.createElement("tr");
    const triple = (entry.triple || [])
      .map((id) => labelOf(id, labels))
      .join(" / ");
    const cells = [
      entry.round,
      triple,
      `#${entry.new_id}`,
      fmt(entry.score),
      fmt(entry.score_std),
      fmt(entry.geo),
      fmt(entry.ordinal),
      fmt(entry.overlap, 3),
    ];
    cells.forEach((value, index) => {
      const td = document.createElement("td");
      td.textContent = value;
      if (index >= 3) td.classList.add("num");
      tr.appendChild(td);
    });
    historyBody.appendChild(tr);
  }
}

function renderBranchTransitions(tree, labels) {
  const nodes = (tree && tree.nodes) || [];
  const rows = [];
  for (const node of nodes) {
    if (!node.branch_labels || !node.branch_labels.length) continue;
    const known = labels[node.id] !== undefined;
    const branchName = known ? labels[node.id] : (node.label || `#${node.id}`);
    for (const label of node.branch_labels) {
      rows.push({ branchName, ...label });
    }
  }
  if (!rows.length) {
    branchTable.innerHTML =
      '<p class="hint">Sem transições anotadas (dados de estado ausentes ou nenhum passo).</p>';
    return;
  }
  let html =
    '<div class="table-wrap"><table><thead><tr>' +
    '<th>Ramo (→)</th><th>Homólogo</th><th>Transição</th>' +
    '<th>Transição morfológica</th></tr></thead><tbody>';
  for (const row of rows) {
    const morph =
      `${row.from_phrase || row.from} → ${row.to_phrase || row.to}`;
    html +=
      `<tr><td>${escapeHtml(row.branchName)}</td>` +
      `<td class="num">h${escapeHtml(row.homologue)}</td>` +
      `<td>${escapeHtml(row.from)}→${escapeHtml(row.to)}</td>` +
      `<td>${escapeHtml(morph)}</td></tr>`;
  }
  html += "</tbody></table></div>";
  branchTable.innerHTML = html;
}

function setParsimonyInfo(tree) {
  if (tree && tree.parsimony_steps !== null &&
      tree.parsimony_steps !== undefined) {
    parsimonyInfo.textContent =
      `Anotação parsimônia (Fitch/Sankoff): ${tree.parsimony_steps} ` +
      `passo(s) em ${tree.parsimony_characters || 0} caracteres.`;
  } else {
    parsimonyInfo.textContent =
      "Sem anotação de parsimônia para esta árvore.";
  }
}

function renderSearchInfo(payload) {
  const model = payload.model || "fusion";
  if (model === "fusion") {
    searchDetails.hidden = true;
    searchInfo.innerHTML = "";
    return;
  }
  const stats = payload.result.stats || {};
  const info = {
    model,
    search: payload.search || stats.search,
    log_likelihood: stats.log_likelihood,
    n_characters: stats.n_characters,
    search_stats: stats.search_stats,
    geometry: stats.geometry,
    approximated_characters: stats.approximated_characters,
  };
  let html = `<pre>${escapeHtml(JSON.stringify(info, null, 2))}</pre>`;
  const support = payload.result.support || [];
  if (support.length) {
    html +=
      '<h3>Suporte de clados</h3><div class="table-wrap"><table><thead><tr>' +
      '<th>Clado</th><th>Suporte</th></tr></thead><tbody>';
    for (const item of support.slice(0, 60)) {
      html +=
        `<tr><td>${escapeHtml((item.clade_labels || []).join(", "))}</td>` +
        `<td class="num">${fmt(item.probability, 4)}</td></tr>`;
    }
    html += "</tbody></table></div>";
  }
  searchInfo.innerHTML = html;
  searchDetails.hidden = false;
}

function populateRootSelect(labels) {
  rootSelect.innerHTML = '<option value="">Raiz original</option>';
  labels.forEach((label, index) => {
    const option = document.createElement("option");
    option.value = String(index);
    option.textContent = label;
    rootSelect.appendChild(option);
  });
  rootSelect.disabled = false;
  rootSelect.value = "";
}

function populateTreeView(payload) {
  treeViewSelect.innerHTML = '<option value="best">Melhor árvore</option>';
  if (payload.consensus) {
    const option = document.createElement("option");
    option.value = "consensus";
    option.textContent = "Consenso de maioria";
    treeViewSelect.appendChild(option);
    treeViewSelect.disabled = false;
  } else {
    treeViewSelect.disabled = true;
  }
  treeViewSelect.value = "best";
}

function displayCurrentTree(tree, labels) {
  renderTree(tree, labels);
  renderBranchTransitions(tree, labels);
  setParsimonyInfo(tree);
}

function renderLogs(payload) {
  const logs = payload.logs || [];
  logsContent.textContent = logs.length
    ? logs.join("\n")
    : "Sem logs de reconstrução para esta execução.";
}

function stopTimeline() {
  if (timelineTimer !== null) {
    clearTimeout(timelineTimer);
    timelineTimer = null;
  }
  timelinePlaying = false;
  timelineToggle.textContent = "Reproduzir";
}

function renderTimelineFrame() {
  if (!timelineFrames.length) return;
  const frame = timelineFrames[timelineIndex];
  const labels = (lastPayload && lastPayload.labels) || [];
  renderTree(frame.tree, labels, timelineContainer);
  let caption =
    `Quadro ${timelineIndex + 1}/${timelineFrames.length} — ` +
    `${frame.label || ""}`;
  if (frame.log_likelihood !== null && frame.log_likelihood !== undefined) {
    caption += ` · logL ${fmt(frame.log_likelihood, 2)}`;
  }
  if (frame.final) caption += " · final";
  timelineCaption.textContent = caption;
}

function scheduleTimeline() {
  if (!timelinePlaying) return;
  timelineTimer = setTimeout(() => {
    timelineTimer = null;
    if (!timelinePlaying) return;
    if (timelineIndex >= timelineFrames.length - 1) {
      stopTimeline();
      return;
    }
    timelineIndex += 1;
    renderTimelineFrame();
    if (timelineIndex >= timelineFrames.length - 1) {
      stopTimeline();
    } else {
      scheduleTimeline();
    }
  }, TIMELINE_INTERVAL_MS);
}

function startTimeline() {
  if (!timelineFrames.length) return;
  if (timelineIndex >= timelineFrames.length - 1) {
    timelineIndex = 0;
    renderTimelineFrame();
  }
  timelinePlaying = true;
  timelineToggle.textContent = "Pausar";
  scheduleTimeline();
}

function populateTimeline(payload) {
  stopTimeline();
  timelineFrames = payload.timeline || [];
  timelineIndex = 0;
  if (!timelineFrames.length) {
    timelineContainer.innerHTML =
      '<div class="tree-empty">Sem quadros de time-lapse.</div>';
    timelineCaption.textContent = "";
    timelineToggle.disabled = true;
    timelineRestart.disabled = true;
    return;
  }
  timelineToggle.disabled = false;
  timelineRestart.disabled = false;
  renderTimelineFrame();
  timelineToggle.textContent = "Reproduzir";
}

function activateTab(name) {
  for (const button of tabButtons) {
    const active = button.dataset.tab === name;
    button.classList.toggle("active", active);
    button.setAttribute("aria-selected", active ? "true" : "false");
  }
  for (const panel of tabPanels) {
    panel.hidden = panel.id !== `panel-${name}`;
  }
  if (name !== "timeline") {
    stopTimeline();
    return;
  }
  if (timelineFrames.length && !timelinePlaying) {
    if (timelineIndex >= timelineFrames.length - 1) {
      timelineIndex = 0;
      renderTimelineFrame();
    }
    timelinePlaying = true;
    timelineToggle.textContent = "Pausar";
    scheduleTimeline();
  }
}

function render(payload) {
  const model = payload.model || "fusion";
  renderSummary(payload);
  treeTitle.textContent =
    model === "fusion" ? "Árvore de fusões" : "Árvore inferida";
  displayCurrentTree(payload.tree, payload.labels || []);
  renderHistory(payload.result.history || [], payload.labels || []);
  historyCard.hidden = !(payload.result.history || []).length;
  renderSearchInfo(payload);
  renderLogs(payload);
  populateTimeline(payload);
  activateTab("tree");
  resultsEl.hidden = false;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const file = fileInput.files && fileInput.files[0];
  if (!file) {
    setStatus("Escolha um arquivo CSV.", true);
    return;
  }
  runButton.disabled = true;
  setStatus("Lendo o arquivo e executando a inferência…");
  try {
    const csvText = await file.text();
    const relationsFile =
      relationsFileInput.files && relationsFileInput.files[0];
    const relationsText = relationsFile ? await relationsFile.text() : "";
    lastCsvText = csvText;
    lastRelationsText = relationsText;
    const response = await fetch("/api/tree", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        csv_text: csvText,
        relations_csv: relationsText,
        options: buildOptions(),
      }),
    });
    const payload = await response.json();
    if (!response.ok || !payload.ok) {
      throw new Error(payload.error || `HTTP ${response.status}`);
    }
    lastPayload = payload;
    baseTrees = {
      best: clone(payload.tree),
      consensus: payload.consensus ? clone(payload.consensus) : null,
    };
    currentView = "best";
    currentBaseTree = clone(baseTrees.best);
    populateTreeView(payload);
    populateRootSelect(payload.labels || []);
    render(payload);
    const model = payload.model || "fusion";
    if (model === "fusion") {
      setStatus(
        `Concluído: ${payload.result.stats.rounds} rodada(s) de fusão.`
      );
    } else {
      setStatus(
        `Concluído: ${modelLabel(model)}, ${searchLabel(payload.search)} — ` +
        `log-likelihood ${fmt(payload.result.stats.log_likelihood, 2)}.`
      );
    }
  } catch (error) {
    setStatus(`Erro: ${error.message}`, true);
  } finally {
    runButton.disabled = false;
  }
});

treeViewSelect.addEventListener("change", () => {
  if (!lastPayload) return;
  currentView = treeViewSelect.value;
  currentBaseTree = clone(baseTrees[currentView] || baseTrees.best);
  lastPayload.tree = clone(currentBaseTree);
  populateRootSelect(lastPayload.labels || []);
  renderSummary(lastPayload);
  displayCurrentTree(currentBaseTree, lastPayload.labels || []);
  setStatus(
    currentView === "consensus"
      ? "Exibindo o consenso de maioria."
      : "Exibindo a melhor árvore."
  );
});

rootSelect.addEventListener("change", async () => {
  if (!lastPayload || !currentBaseTree) return;
  const value = rootSelect.value;
  try {
    if (value === "") {
      const restored = clone(currentBaseTree);
      lastPayload.tree = restored;
      renderSummary(lastPayload);
      displayCurrentTree(restored, lastPayload.labels || []);
      setStatus("Raiz original restaurada.");
      return;
    }
    setStatus("Re-enraizando a árvore…");
    const response = await fetch("/api/reroot", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        csv_text: lastCsvText,
        tree: currentBaseTree,
        root_id: Number(value),
      }),
    });
    const data = await response.json();
    if (!response.ok || !data.ok) {
      throw new Error(data.error || `HTTP ${response.status}`);
    }
    lastPayload.tree = data.tree;
    renderSummary(lastPayload);
    displayCurrentTree(data.tree, lastPayload.labels || []);
    setStatus(
      `Árvore enraizada em ${lastPayload.labels[Number(value)] || value}.`
    );
  } catch (error) {
    setStatus(`Erro: ${error.message}`, true);
  }
});

downloadButton.addEventListener("click", () => {
  if (!lastPayload) return;
  const blob = new Blob([JSON.stringify(lastPayload, null, 2)], {
    type: "application/json",
  });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "resultado-filomaid.json";
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
});

for (const button of tabButtons) {
  button.addEventListener("click", () => {
    activateTab(button.dataset.tab);
  });
}

timelineToggle.addEventListener("click", () => {
  if (!timelineFrames.length) return;
  if (timelinePlaying) {
    stopTimeline();
  } else {
    startTimeline();
  }
});

timelineRestart.addEventListener("click", () => {
  if (!timelineFrames.length) return;
  stopTimeline();
  timelineIndex = 0;
  renderTimelineFrame();
  startTimeline();
});

document.getElementById("model").addEventListener("change", updateOptionVisibility);
document.getElementById("search").addEventListener("change", updateOptionVisibility);
updateOptionVisibility();

fetch("/api/version")
  .then((response) => response.json())
  .then((data) => {
    if (!data || !data.ok) return;
    const target = document.getElementById("app-version");
    if (target) target.textContent = data.release || data.version || "";
  })
  .catch(() => {
    // A versão estática do HTML permanece como fallback.
  });

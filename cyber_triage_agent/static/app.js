const state = {
  samples: [],
  selected: null,
};

const $ = (id) => document.getElementById(id);

function pretty(value) {
  return JSON.stringify(value, null, 2);
}

function setMetric(id, value) {
  $(id).textContent = value || "-";
}

function setSeverityClass(severity) {
  const metric = $("severity").closest(".metric");
  metric.classList.remove("severity-critical", "severity-high", "severity-medium");
  if (severity === "critical") metric.classList.add("severity-critical");
  if (severity === "high") metric.classList.add("severity-high");
  if (severity === "medium") metric.classList.add("severity-medium");
}

function loadSelectedSample() {
  const sample = state.samples.find((item) => item.id === $("sampleSelect").value);
  state.selected = sample;
  $("incidentJson").value = pretty(sample);
  $("inputError").textContent = "";
}

function renderResult(result) {
  setMetric("disposition", result.disposition);
  setMetric("severity", result.severity);
  setMetric("category", result.category);
  setMetric("confidence", String(result.confidence));
  setSeverityClass(result.severity);

  $("actionsList").innerHTML = "";
  for (const action of result.immediate_actions || []) {
    const li = document.createElement("li");
    li.textContent = action;
    $("actionsList").appendChild(li);
  }

  $("knowledgeList").innerHTML = "";
  for (const hit of result.relevant_knowledge || []) {
    const item = document.createElement("div");
    item.className = "knowledge-item";
    item.innerHTML = `<strong>${hit.title}</strong><span>${hit.category} / ${hit.severity_hint} / score ${hit.score}</span>`;
    $("knowledgeList").appendChild(item);
  }

  $("report").textContent = result.report;
}

async function runTriage() {
  $("inputError").textContent = "";
  $("runButton").disabled = true;
  $("runButton").querySelector("span").textContent = "Running";
  try {
    const incident = JSON.parse($("incidentJson").value);
    const response = await fetch("/api/triage", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(incident),
    });
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || "Triage failed");
    }
    renderResult(await response.json());
  } catch (error) {
    $("inputError").textContent = error.message;
  } finally {
    $("runButton").disabled = false;
    $("runButton").querySelector("span").textContent = "Run triage";
  }
}

async function init() {
  const response = await fetch("/api/samples");
  state.samples = await response.json();
  $("sampleSelect").innerHTML = state.samples
    .map((sample) => `<option value="${sample.id}">${sample.id}</option>`)
    .join("");
  $("sampleSelect").addEventListener("change", loadSelectedSample);
  $("resetButton").addEventListener("click", loadSelectedSample);
  $("runButton").addEventListener("click", runTriage);
  loadSelectedSample();
  await runTriage();
  if (window.triageIcons) window.triageIcons.createIcons();
}

init();

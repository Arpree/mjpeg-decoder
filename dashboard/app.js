let dashboardState = null;

function applyMetrics(metrics) {
  const [revenue, tasks, users, conversion] = metrics;
  document.getElementById("activeNodes").textContent = revenue.value;
  document.getElementById("criticalAlerts").textContent = tasks.value;
  document.getElementById("trafficVolume").textContent = users.value;
  document.getElementById("apiLatency").textContent = conversion.value;
}

function renderTrafficChart(data) {
  const chart = document.getElementById("trafficChart");
  chart.innerHTML = "";

  data.forEach((item) => {
    const bar = document.createElement("article");
    bar.className = "bar";

    const value = document.createElement("span");
    value.className = "bar-value";
    value.textContent = `$${item.value}K`;

    const fill = document.createElement("div");
    fill.className = "bar-fill";
    fill.style.height = `${item.value * 2.1}px`;

    const label = document.createElement("span");
    label.className = "bar-label";
    label.textContent = item.label;

    bar.append(value, fill, label);
    chart.appendChild(bar);
  });
}

function renderIncidents(items) {
  const list = document.getElementById("incidentList");
  list.innerHTML = "";

  items.forEach((incident) => {
    const item = document.createElement("li");
    item.className = "incident-item";

    const content = document.createElement("div");
    const title = document.createElement("strong");
    title.textContent = incident.title;
    const meta = document.createElement("div");
    meta.className = "incident-meta";
    meta.textContent = incident.time;
    content.append(title, meta);

    const severity = document.createElement("span");
    severity.className = `severity severity-${incident.severity}`;
    severity.textContent = incident.severity;

    item.append(content, severity);
    list.appendChild(item);
  });
}

function renderAvailability(items) {
  const group = document.getElementById("availabilityRings");
  group.innerHTML = "";

  items.forEach((item) => {
    const card = document.createElement("div");
    card.className = "ring-card";

    const ring = document.createElement("div");
    ring.className = "ring";
    ring.style.setProperty("--value", item.percent);
    ring.textContent = `${item.percent}%`;

    const label = document.createElement("strong");
    label.textContent = item.label;

    card.append(ring, label);
    group.appendChild(card);
  });
}

function renderServices(items) {
  const rows = document.getElementById("serviceRows");
  rows.innerHTML = "";

  items.forEach((service) => {
    const row = document.createElement("tr");
    const stateClass =
      service.state === "Critical"
        ? "state-pill state-critical"
        : service.state === "Degraded"
          ? "state-pill state-degraded"
          : "state-pill";

    row.innerHTML = `
      <td>${service.name}</td>
      <td><span class="${stateClass}">${service.state}</span></td>
      <td>${service.velocity}</td>
      <td>${service.target}</td>
    `;

    rows.appendChild(row);
  });
}

function randomizeTraffic() {
  dashboardState.channels.forEach((item) => {
    item.value = Math.max(48, Math.min(96, item.value + Math.round((Math.random() - 0.5) * 20)));
  });

  renderTrafficChart(dashboardState.channels);
}

async function loadDashboard() {
  const response = await fetch("/api/dashboard");
  dashboardState = await response.json();

  applyMetrics(dashboardState.metrics);
  renderTrafficChart(dashboardState.channels);
  renderIncidents(dashboardState.updates);
  renderAvailability(dashboardState.goals);
  renderServices(dashboardState.teams);
}

async function generateInsight(question) {
  const status = document.getElementById("insightStatus");
  const answer = document.getElementById("insightAnswer");

  status.textContent = "Generating insight...";
  answer.textContent = "";

  try {
    const response = await fetch("/api/insights", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ question }),
    });

    const payload = await response.json();

    if (!response.ok) {
      throw new Error(payload.error || "Request failed");
    }

    status.textContent =
      payload.source === "openai"
        ? "Insight generated with OpenAI."
        : "Fallback response shown. Add OPENAI_API_KEY for live AI.";
    answer.textContent = payload.answer;
  } catch (error) {
    status.textContent = "Could not generate insight.";
    answer.textContent = error.message;
  }
}

document.getElementById("shuffleData").addEventListener("click", randomizeTraffic);
document.getElementById("insightForm").addEventListener("submit", (event) => {
  event.preventDefault();
  const question = document.getElementById("insightQuestion").value.trim();
  generateInsight(question);
});

loadDashboard();

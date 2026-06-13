const http = require("http");
const fs = require("fs");
const path = require("path");
const { URL } = require("url");

const PORT = Number(process.env.PORT || 3000);
const ROOT = __dirname;
const DASHBOARD_DIR = path.join(ROOT, "dashboard");
const OPENAI_API_KEY = process.env.OPENAI_API_KEY || "";
const OPENAI_MODEL = process.env.OPENAI_MODEL || "gpt-4.1-mini";

const dashboardData = {
  hero: {
    growth: "18.6%",
    growthNote: "Compared with the previous 30 days",
  },
  metrics: [
    { label: "Total Revenue", value: "$128K", note: "+12% from last month" },
    { label: "Open Tasks", value: "14", note: "5 due this week" },
    { label: "Active Users", value: "18.4K", note: "Highest engagement on Friday" },
    { label: "Conversion Rate", value: "4.8%", note: "Above quarterly benchmark" },
  ],
  channels: [
    { label: "Direct", value: 72 },
    { label: "Partners", value: 86 },
    { label: "Retail", value: 61 },
    { label: "Online", value: 78 },
    { label: "Enterprise", value: 92 },
    { label: "Renewals", value: 68 },
  ],
  updates: [
    { title: "Sales review deck shared with leadership", time: "5 min ago", severity: "high" },
    { title: "Inventory variance flagged for approval", time: "18 min ago", severity: "medium" },
    { title: "Customer onboarding workflow completed", time: "42 min ago", severity: "low" },
    { title: "Campaign performance report refreshed", time: "1 hr ago", severity: "medium" },
  ],
  goals: [
    { label: "Sales", percent: 91 },
    { label: "Ops", percent: 84 },
    { label: "Product", percent: 88 },
  ],
  teams: [
    { name: "Sales", status: "Healthy", velocity: "28 tasks", target: "112%" },
    { name: "Marketing", status: "Degraded", velocity: "17 tasks", target: "94%" },
    { name: "Operations", status: "Healthy", velocity: "21 tasks", target: "108%" },
    { name: "Support", status: "Critical", velocity: "12 tasks", target: "81%" },
  ],
};

const mimeTypes = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "application/javascript; charset=utf-8",
  ".json": "application/json; charset=utf-8",
};

function sendJson(res, statusCode, payload) {
  res.writeHead(statusCode, { "Content-Type": mimeTypes[".json"] });
  res.end(JSON.stringify(payload));
}

function sendFile(res, filePath) {
  const ext = path.extname(filePath).toLowerCase();
  const contentType = mimeTypes[ext] || "application/octet-stream";

  fs.readFile(filePath, (error, data) => {
    if (error) {
      sendJson(res, 404, { error: "File not found" });
      return;
    }

    res.writeHead(200, { "Content-Type": contentType });
    res.end(data);
  });
}

async function readJsonBody(req) {
  const chunks = [];

  for await (const chunk of req) {
    chunks.push(chunk);
  }

  const raw = Buffer.concat(chunks).toString("utf8").trim();
  return raw ? JSON.parse(raw) : {};
}

function buildFallbackInsight(question) {
  const prompt = question || "Summarize the dashboard";
  return {
    answer:
      `AI mode is ready, but no OpenAI API key is configured yet. ` +
      `Once you set OPENAI_API_KEY, this panel can answer prompts like: "${prompt}".`,
    source: "fallback",
  };
}

function createInsightPrompt(question, data) {
  return [
    "You are an analytics copilot inside a business dashboard.",
    "Answer clearly and briefly with practical business insight.",
    "Prefer bullets when useful. Mention risks, opportunities, and one recommendation.",
    `User question: ${question || "Summarize the dashboard and highlight priorities."}`,
    `Dashboard data: ${JSON.stringify(data)}`,
  ].join("\n");
}

async function generateInsight(question) {
  if (!OPENAI_API_KEY) {
    return buildFallbackInsight(question);
  }

  const response = await fetch("https://api.openai.com/v1/responses", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${OPENAI_API_KEY}`,
    },
    body: JSON.stringify({
      model: OPENAI_MODEL,
      input: createInsightPrompt(question, dashboardData),
    }),
  });

  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(`OpenAI request failed: ${response.status} ${errorText}`);
  }

  const payload = await response.json();
  const answer = payload.output_text || "No insight text returned.";
  return { answer, source: "openai" };
}

const server = http.createServer(async (req, res) => {
  try {
    const url = new URL(req.url, `http://${req.headers.host}`);

    if (req.method === "GET" && url.pathname === "/api/dashboard") {
      sendJson(res, 200, dashboardData);
      return;
    }

    if (req.method === "POST" && url.pathname === "/api/insights") {
      const body = await readJsonBody(req);
      const result = await generateInsight(body.question);
      sendJson(res, 200, result);
      return;
    }

    const requestedPath = url.pathname === "/" ? "/index.html" : url.pathname;
    const safePath = path.normalize(requestedPath).replace(/^(\.\.[/\\])+/, "");
    const filePath = path.join(DASHBOARD_DIR, safePath);

    if (!filePath.startsWith(DASHBOARD_DIR)) {
      sendJson(res, 403, { error: "Forbidden" });
      return;
    }

    sendFile(res, filePath);
  } catch (error) {
    sendJson(res, 500, { error: error.message });
  }
});

server.listen(PORT, () => {
  console.log(`Dashboard server running at http://localhost:${PORT}`);
});

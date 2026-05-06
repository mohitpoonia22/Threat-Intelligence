const BASE = "/api/threats";

export async function fetchStats() {
  const r = await fetch(`${BASE}/stats`);
  if (!r.ok) throw new Error("Failed to fetch stats");
  return r.json();
}

export async function fetchIndicators({ type, minRisk = 0, limit = 100 } = {}) {
  const params = new URLSearchParams({ min_risk: minRisk, limit });
  if (type) params.set("indicator_type", type);
  const r = await fetch(`${BASE}/?${params}`);
  if (!r.ok) throw new Error("Failed to fetch indicators");
  return r.json();
}

export async function lookupIndicator(indicator, indicatorType = "ip") {
  const params = new URLSearchParams({ indicator_type: indicatorType });
  const r = await fetch(`${BASE}/lookup/${encodeURIComponent(indicator)}?${params}`);
  if (!r.ok) throw new Error("Lookup failed");
  return r.json();
}

export async function triggerTraining() {
  const r = await fetch(`${BASE}/train`, { method: "POST" });
  if (!r.ok) throw new Error("Training request failed");
  return r.json();
}

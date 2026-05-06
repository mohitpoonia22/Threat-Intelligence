import { useState } from "react";
import { lookupIndicator } from "../api";

function RiskBadge({ score }) {
  const pct = Math.round(score * 100);
  const color = pct >= 70 ? "#f78166" : pct >= 40 ? "#ffa657" : "#3fb950";
  return (
    <span style={{ background: color, color: "#0d1117", borderRadius: 4, padding: "2px 8px", fontWeight: 700 }}>
      {pct}% risk
    </span>
  );
}

export default function LookupPanel() {
  const [input, setInput] = useState("");
  const [type, setType] = useState("ip");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  async function handleLookup() {
    if (!input.trim()) return;
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const data = await lookupIndicator(input.trim(), type);
      setResult(data);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="card">
      <h3 style={{ marginBottom: 16, fontSize: "1rem", color: "#8b949e" }}>Indicator Lookup</h3>
      <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
        <input
          style={{ flex: 1, minWidth: 200 }}
          placeholder="IP address, domain, or file hash"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && handleLookup()}
        />
        <select
          value={type}
          onChange={(e) => setType(e.target.value)}
          style={{ background: "#161b22", border: "1px solid #30363d", color: "#e6edf3", borderRadius: 6, padding: "8px 12px" }}
        >
          <option value="ip">IP</option>
          <option value="domain">Domain</option>
          <option value="hash">Hash</option>
        </select>
        <button onClick={handleLookup} disabled={loading}>
          {loading ? "Checking…" : "Lookup"}
        </button>
      </div>

      {error && <p style={{ color: "#f78166", marginTop: 12 }}>{error}</p>}

      {result && (
        <div style={{ marginTop: 16 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 12 }}>
            <strong>{input}</strong>
            <RiskBadge score={result.risk_score ?? 0} />
          </div>
          <pre style={{ background: "#0d1117", padding: 12, borderRadius: 6, fontSize: "0.78rem", overflowX: "auto", color: "#e6edf3" }}>
            {JSON.stringify(result, null, 2)}
          </pre>
        </div>
      )}
    </div>
  );
}

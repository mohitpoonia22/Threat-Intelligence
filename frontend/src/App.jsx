import { useEffect, useState } from "react";
import { fetchIndicators, fetchStats, triggerTraining } from "./api";
import IndicatorTable from "./components/IndicatorTable";
import LookupPanel from "./components/LookupPanel";
import PieChart from "./components/PieChart";
import StatCard from "./components/StatCard";

const GRID = { display: "grid", gap: 16 };

export default function App() {
  const [stats, setStats] = useState(null);
  const [indicators, setIndicators] = useState([]);
  const [typeFilter, setTypeFilter] = useState("");
  const [training, setTraining] = useState(false);
  const [trainMsg, setTrainMsg] = useState("");

  async function load() {
    try {
      const [s, rows] = await Promise.all([
        fetchStats(),
        fetchIndicators({ type: typeFilter || undefined }),
      ]);
      setStats(s);
      setIndicators(rows);
    } catch (_) {}
  }

  useEffect(() => { load(); }, [typeFilter]);

  async function handleTrain() {
    setTraining(true);
    setTrainMsg("");
    try {
      await triggerTraining();
      setTrainMsg("Model trained. Rescoring complete.");
      load();
    } catch (e) {
      setTrainMsg("Training failed: " + e.message);
    } finally {
      setTraining(false);
    }
  }

  return (
    <div style={{ maxWidth: 1200, margin: "0 auto", padding: "24px 16px" }}>
      {/* Header */}
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 24, flexWrap: "wrap", gap: 12 }}>
        <h1 style={{ fontSize: "1.4rem", fontWeight: 700 }}>
          Threat Intelligence Dashboard
        </h1>
        <div style={{ display: "flex", gap: 10, alignItems: "center" }}>
          <button onClick={load} style={{ background: "#30363d" }}>Refresh</button>
          <button onClick={handleTrain} disabled={training}>
            {training ? "Training…" : "Train ML Model"}
          </button>
        </div>
      </div>
      {trainMsg && <p style={{ color: "#3fb950", marginBottom: 16, fontSize: "0.85rem" }}>{trainMsg}</p>}

      {/* Stat cards */}
      {stats && (
        <div style={{ ...GRID, gridTemplateColumns: "repeat(auto-fill, minmax(160px, 1fr))", marginBottom: 24 }}>
          <StatCard label="Total Indicators" value={stats.total} />
          <StatCard label="Malicious" value={stats.malicious} accent="#f78166" />
          <StatCard label="Benign" value={stats.total - stats.malicious} accent="#3fb950" />
          <StatCard label="Sources" value={Object.keys(stats.by_source).length} accent="#d2a8ff" />
        </div>
      )}

      {/* Charts */}
      {stats && (
        <div style={{ ...GRID, gridTemplateColumns: "repeat(auto-fill, minmax(280px, 1fr))", marginBottom: 24 }}>
          {Object.keys(stats.by_type).length > 0 && (
            <PieChart title="By Type" dataMap={stats.by_type} />
          )}
          {Object.keys(stats.by_source).length > 0 && (
            <PieChart title="By Source" dataMap={stats.by_source} />
          )}
          {Object.keys(stats.top_countries).length > 0 && (
            <PieChart title="Top Countries" dataMap={stats.top_countries} />
          )}
        </div>
      )}

      {/* Lookup */}
      <div style={{ marginBottom: 24 }}>
        <LookupPanel />
      </div>

      {/* Table */}
      <div className="card">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16, flexWrap: "wrap", gap: 8 }}>
          <h3 style={{ fontSize: "1rem", color: "#8b949e" }}>Indicators (sorted by risk)</h3>
          <select
            value={typeFilter}
            onChange={(e) => setTypeFilter(e.target.value)}
            style={{ background: "#0d1117", border: "1px solid #30363d", color: "#e6edf3", borderRadius: 6, padding: "6px 10px", fontSize: "0.85rem" }}
          >
            <option value="">All types</option>
            <option value="ip">IP</option>
            <option value="domain">Domain</option>
            <option value="hash">Hash</option>
          </select>
        </div>
        <IndicatorTable rows={indicators} />
      </div>
    </div>
  );
}

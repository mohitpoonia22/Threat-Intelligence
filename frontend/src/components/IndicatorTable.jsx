function RiskBar({ score }) {
  const pct = Math.round(score * 100);
  const color = pct >= 70 ? "#f78166" : pct >= 40 ? "#ffa657" : "#3fb950";
  return (
    <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
      <div style={{ flex: 1, background: "#30363d", borderRadius: 4, height: 8, overflow: "hidden" }}>
        <div style={{ width: `${pct}%`, background: color, height: "100%", borderRadius: 4 }} />
      </div>
      <span style={{ fontSize: "0.8rem", color, minWidth: 32 }}>{pct}%</span>
    </div>
  );
}

export default function IndicatorTable({ rows }) {
  if (!rows?.length) {
    return <p style={{ color: "#8b949e" }}>No indicators to display. Fetch some data first.</p>;
  }

  return (
    <div style={{ overflowX: "auto" }}>
      <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "0.85rem" }}>
        <thead>
          <tr style={{ color: "#8b949e", borderBottom: "1px solid #30363d" }}>
            {["Indicator", "Type", "Source", "Country", "Abuse Score", "Risk Score"].map((h) => (
              <th key={h} style={{ padding: "10px 12px", textAlign: "left", whiteSpace: "nowrap" }}>{h}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.id} style={{ borderBottom: "1px solid #21262d" }}>
              <td style={{ padding: "10px 12px", fontFamily: "monospace", maxWidth: 240, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>{r.indicator}</td>
              <td style={{ padding: "10px 12px" }}>{r.indicator_type}</td>
              <td style={{ padding: "10px 12px" }}>{r.source}</td>
              <td style={{ padding: "10px 12px" }}>{r.country ?? "—"}</td>
              <td style={{ padding: "10px 12px" }}>{r.abuse_score.toFixed(1)}</td>
              <td style={{ padding: "10px 12px", minWidth: 140 }}><RiskBar score={r.risk_score} /></td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

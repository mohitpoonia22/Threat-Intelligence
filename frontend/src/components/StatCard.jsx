export default function StatCard({ label, value, accent }) {
  return (
    <div className="card" style={{ textAlign: "center" }}>
      <div style={{ fontSize: "2rem", fontWeight: 700, color: accent ?? "#58a6ff" }}>
        {value ?? "—"}
      </div>
      <div style={{ marginTop: 6, color: "#8b949e", fontSize: "0.85rem" }}>{label}</div>
    </div>
  );
}

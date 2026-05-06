import { ArcElement, Chart as ChartJS, Legend, Tooltip } from "chart.js";
import { Pie } from "react-chartjs-2";

ChartJS.register(ArcElement, Tooltip, Legend);

const COLORS = ["#58a6ff", "#f78166", "#3fb950", "#d2a8ff", "#ffa657", "#79c0ff"];

export default function PieChart({ title, dataMap }) {
  const labels = Object.keys(dataMap);
  const values = Object.values(dataMap);

  const data = {
    labels,
    datasets: [{ data: values, backgroundColor: COLORS.slice(0, labels.length), borderWidth: 0 }],
  };

  const options = {
    plugins: { legend: { labels: { color: "#e6edf3" } } },
    maintainAspectRatio: false,
  };

  return (
    <div className="card">
      <h3 style={{ marginBottom: 16, fontSize: "1rem", color: "#8b949e" }}>{title}</h3>
      <div style={{ height: 220 }}>
        <Pie data={data} options={options} />
      </div>
    </div>
  );
}

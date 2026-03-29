import React from "react";

export default function HealthBadge({ healthy, deployments }) {
  const color = healthy ? "#4caf50" : "#f44336";
  const label = healthy ? "正常運行" : "異常";
  return (
    <div style={{ marginBottom: 24 }}>
      <h3>Controller 狀態：<span style={{ color, marginLeft: 8 }}>{label}</span></h3>
      <table border="1" cellPadding="8" style={{ borderCollapse: "collapse" }}>
        <thead><tr><th>Deployment</th><th>Ready / Desired</th></tr></thead>
        <tbody>
          {deployments.map((d) => (
            <tr key={d.name}><td>{d.name}</td><td>{d.readyReplicas} / {d.desiredReplicas}</td></tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

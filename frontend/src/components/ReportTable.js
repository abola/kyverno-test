import React from "react";

export default function ReportTable({ reports, filter, onFilterChange }) {
  const filtered = reports.filter((r) => {
    if (filter.policy && !r.policy.includes(filter.policy)) return false;
    if (filter.namespace && !r.resource.namespace.includes(filter.namespace)) return false;
    return true;
  });

  return (
    <div>
      <div style={{ marginBottom: 16 }}>
        <input placeholder="篩選 Policy..." value={filter.policy} onChange={(e) => onFilterChange({ ...filter, policy: e.target.value })} style={{ marginRight: 8 }} />
        <input placeholder="篩選 Namespace..." value={filter.namespace} onChange={(e) => onFilterChange({ ...filter, namespace: e.target.value })} />
      </div>
      <table border="1" cellPadding="8" style={{ borderCollapse: "collapse", width: "100%" }}>
        <thead><tr><th>Policy</th><th>結果</th><th>嚴重程度</th><th>資源</th><th>Namespace</th><th>訊息</th></tr></thead>
        <tbody>
          {filtered.map((r, i) => (
            <tr key={i}>
              <td>{r.policy}</td>
              <td style={{ color: r.result === "fail" ? "red" : "orange" }}>{r.result}</td>
              <td>{r.severity}</td>
              <td>{r.resource.kind}/{r.resource.name}</td>
              <td>{r.resource.namespace}</td>
              <td>{r.message}</td>
            </tr>
          ))}
          {filtered.length === 0 && <tr><td colSpan="6" style={{ textAlign: "center" }}>無違規紀錄</td></tr>}
        </tbody>
      </table>
    </div>
  );
}

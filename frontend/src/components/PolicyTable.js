import React from "react";

export default function PolicyTable({ policies }) {
  return (
    <div>
      <h3>Policy 列表</h3>
      <table border="1" cellPadding="8" style={{ borderCollapse: "collapse", width: "100%" }}>
        <thead><tr><th>名稱</th><th>類型</th><th>動作</th><th>本系統管理</th></tr></thead>
        <tbody>
          {policies.map((p) => (
            <tr key={p.name}><td>{p.name}</td><td>{p.type}</td><td>{p.action}</td><td>{p.managedByUs ? "是" : "否"}</td></tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

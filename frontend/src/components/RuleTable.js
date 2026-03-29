import React from "react";

export default function RuleTable({ rules, onEdit, onDelete }) {
  return (
    <table border="1" cellPadding="8" style={{ borderCollapse: "collapse", width: "100%" }}>
      <thead><tr><th>名稱</th><th>Label 值</th><th>Memory Limit</th><th>Namespace 範圍</th><th>操作</th></tr></thead>
      <tbody>
        {rules.map((r) => (
          <tr key={r.name}>
            <td>{r.name}</td><td>{r.labelValue}</td><td>{r.memoryLimit}</td>
            <td>{r.namespaces.join(", ")}</td>
            <td>
              <button onClick={() => onEdit(r)}>編輯</button>{" "}
              <button onClick={() => onDelete(r.name)}>刪除</button>
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

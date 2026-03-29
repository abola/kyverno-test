import React, { useState, useEffect } from "react";

export default function RuleForm({ initial, onSubmit, onCancel }) {
  const [name, setName] = useState("");
  const [labelValue, setLabelValue] = useState("");
  const [memoryLimit, setMemoryLimit] = useState("");
  const [namespaces, setNamespaces] = useState("");

  useEffect(() => {
    if (initial) {
      setName(initial.name || "");
      setLabelValue(initial.labelValue || "");
      setMemoryLimit(initial.memoryLimit || "");
      setNamespaces((initial.namespaces || []).join(", "));
    }
  }, [initial]);

  const isEditing = initial && initial.name;

  const handleSubmit = (e) => {
    e.preventDefault();
    onSubmit({
      name, labelValue, memoryLimit,
      namespaces: namespaces.split(",").map((s) => s.trim()).filter(Boolean),
    });
  };

  return (
    <form onSubmit={handleSubmit} style={{ marginBottom: 24, padding: 16, border: "1px solid #ddd" }}>
      <h3>{isEditing ? "編輯規則" : "新增規則"}</h3>
      <div style={{ marginBottom: 8 }}><label>名稱：</label><input value={name} onChange={(e) => setName(e.target.value)} disabled={isEditing} required /></div>
      <div style={{ marginBottom: 8 }}><label>Label 值：</label><input value={labelValue} onChange={(e) => setLabelValue(e.target.value)} required /></div>
      <div style={{ marginBottom: 8 }}><label>Memory Limit：</label><input value={memoryLimit} onChange={(e) => setMemoryLimit(e.target.value)} placeholder="256Mi" required /></div>
      <div style={{ marginBottom: 8 }}><label>Namespace（逗號分隔）：</label><input value={namespaces} onChange={(e) => setNamespaces(e.target.value)} placeholder="app-web-*" required /></div>
      <button type="submit">{isEditing ? "更新" : "建立"}</button>
      {onCancel && <button type="button" onClick={onCancel} style={{ marginLeft: 8 }}>取消</button>}
    </form>
  );
}

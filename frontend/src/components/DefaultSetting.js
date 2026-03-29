import React, { useState } from "react";

export default function DefaultSetting({ current, onUpdate }) {
  const [value, setValue] = useState(current || "");
  const [saving, setSaving] = useState(false);

  const handleSave = async () => {
    setSaving(true);
    await onUpdate(value);
    setSaving(false);
  };

  return (
    <div style={{ marginTop: 24, padding: 16, border: "1px solid #ddd", background: "#f9f9f9" }}>
      <h3>預設 Memory Limit</h3>
      <p>當 Pod 未匹配任何規則時套用此值。</p>
      <input value={value} onChange={(e) => setValue(e.target.value)} placeholder="128Mi" />
      <button onClick={handleSave} disabled={saving} style={{ marginLeft: 8 }}>{saving ? "儲存中..." : "儲存"}</button>
    </div>
  );
}

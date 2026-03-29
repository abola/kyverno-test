import React, { useState } from "react";
import { Card, Input, Button, Space } from "antd";

export default function DefaultSetting({ current, onUpdate }) {
  const [value, setValue] = useState(current || "");
  const [saving, setSaving] = useState(false);

  const handleSave = async () => {
    setSaving(true);
    await onUpdate(value);
    setSaving(false);
  };

  return (
    <Card title="預設 Memory Limit" style={{ marginTop: 24 }} size="small">
      <p style={{ color: "#888" }}>當 Pod 未匹配任何規則時套用此值。</p>
      <Space>
        <Input value={value} onChange={(e) => setValue(e.target.value)} placeholder="128Mi" style={{ width: 150 }} />
        <Button type="primary" onClick={handleSave} loading={saving}>儲存</Button>
      </Space>
    </Card>
  );
}

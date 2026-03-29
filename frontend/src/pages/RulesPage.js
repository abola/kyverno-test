import React, { useState, useEffect } from "react";
import { Button, Alert, Typography } from "antd";
import { PlusOutlined } from "@ant-design/icons";
import { getMemoryPolicies, createMemoryPolicy, updateMemoryPolicy, deleteMemoryPolicy, getDefault, updateDefault } from "../api";
import RuleTable from "../components/RuleTable";
import RuleForm from "../components/RuleForm";
import DefaultSetting from "../components/DefaultSetting";

const { Title } = Typography;

export default function RulesPage() {
  const [rules, setRules] = useState([]);
  const [defaultLimit, setDefaultLimit] = useState("");
  const [editing, setEditing] = useState(null);
  const [error, setError] = useState(null);

  const load = () => {
    Promise.all([getMemoryPolicies(), getDefault()])
      .then(([r, d]) => { setRules(r); setDefaultLimit(d.memoryLimit); })
      .catch((e) => setError(e.message));
  };

  useEffect(() => { load(); }, []);

  const handleSubmit = async (data) => {
    try {
      if (editing && editing.name) {
        await updateMemoryPolicy(data.name, data);
      } else {
        await createMemoryPolicy(data);
      }
      setEditing(null);
      load();
    } catch (e) { setError(e.message); }
  };

  const handleDelete = async (name) => {
    try { await deleteMemoryPolicy(name); load(); } catch (e) { setError(e.message); }
  };

  const handleUpdateDefault = async (value) => {
    try { await updateDefault({ memoryLimit: value }); setDefaultLimit(value); } catch (e) { setError(e.message); }
  };

  return (
    <div>
      <Title level={3}>規則管理</Title>
      {error && <Alert type="error" message={error} closable onClose={() => setError(null)} style={{ marginBottom: 16 }} />}
      <Button type="primary" icon={<PlusOutlined />} onClick={() => setEditing({})} style={{ marginBottom: 16 }}>
        新增規則
      </Button>
      {editing !== null && <RuleForm initial={editing} onSubmit={handleSubmit} onCancel={() => setEditing(null)} />}
      <RuleTable rules={rules} onEdit={setEditing} onDelete={handleDelete} />
      <DefaultSetting current={defaultLimit} onUpdate={handleUpdateDefault} />
    </div>
  );
}

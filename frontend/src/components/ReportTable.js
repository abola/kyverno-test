import React from "react";
import { Table, Input, Tag, Space } from "antd";

export default function ReportTable({ reports, filter, onFilterChange }) {
  const filtered = reports.filter((r) => {
    if (filter.policy && !r.policy.includes(filter.policy)) return false;
    if (filter.namespace && !r.resource.namespace.includes(filter.namespace)) return false;
    return true;
  });

  const columns = [
    { title: "Policy", dataIndex: "policy", key: "policy" },
    {
      title: "結果",
      dataIndex: "result",
      key: "result",
      render: (v) => <Tag color={v === "fail" ? "error" : "warning"}>{v}</Tag>,
    },
    { title: "嚴重程度", dataIndex: "severity", key: "severity" },
    {
      title: "資源",
      key: "resource",
      render: (_, r) => `${r.resource.kind}/${r.resource.name}`,
    },
    {
      title: "Namespace",
      key: "namespace",
      render: (_, r) => r.resource.namespace,
    },
    { title: "訊息", dataIndex: "message", key: "message", ellipsis: true },
  ];

  return (
    <div>
      <Space style={{ marginBottom: 16 }}>
        <Input placeholder="篩選 Policy..." value={filter.policy} onChange={(e) => onFilterChange({ ...filter, policy: e.target.value })} allowClear />
        <Input placeholder="篩選 Namespace..." value={filter.namespace} onChange={(e) => onFilterChange({ ...filter, namespace: e.target.value })} allowClear />
      </Space>
      <Table columns={columns} dataSource={filtered} rowKey={(_, i) => i} pagination={{ pageSize: 20 }} locale={{ emptyText: "無違規紀錄" }} />
    </div>
  );
}

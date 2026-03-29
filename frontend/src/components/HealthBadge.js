import React from "react";
import { Tag, Table } from "antd";

const columns = [
  { title: "Deployment", dataIndex: "name", key: "name" },
  {
    title: "Ready / Desired",
    key: "replicas",
    render: (_, r) => `${r.readyReplicas} / ${r.desiredReplicas}`,
  },
];

export default function HealthBadge({ healthy, deployments }) {
  return (
    <div style={{ marginBottom: 24 }}>
      <h3>
        Controller 狀態：
        <Tag color={healthy ? "success" : "error"} style={{ marginLeft: 8, fontSize: 14 }}>
          {healthy ? "正常運行" : "異常"}
        </Tag>
      </h3>
      <Table columns={columns} dataSource={deployments} rowKey="name" pagination={false} size="small" />
    </div>
  );
}

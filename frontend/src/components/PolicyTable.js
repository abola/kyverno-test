import React from "react";
import { Table, Tag } from "antd";

const columns = [
  { title: "名稱", dataIndex: "name", key: "name" },
  { title: "類型", dataIndex: "type", key: "type" },
  {
    title: "動作",
    dataIndex: "action",
    key: "action",
    render: (v) => <Tag color={v === "Enforce" ? "red" : "orange"}>{v}</Tag>,
  },
  {
    title: "本系統管理",
    dataIndex: "managedByUs",
    key: "managedByUs",
    render: (v) => <Tag color={v ? "blue" : "default"}>{v ? "是" : "否"}</Tag>,
  },
];

export default function PolicyTable({ policies }) {
  return (
    <div>
      <h3>Policy 列表</h3>
      <Table columns={columns} dataSource={policies} rowKey="name" pagination={false} size="middle" />
    </div>
  );
}

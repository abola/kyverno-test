import React from "react";
import { Table, Button, Popconfirm, Space, Tag } from "antd";
import { EditOutlined, DeleteOutlined } from "@ant-design/icons";

export default function RuleTable({ rules, onEdit, onDelete }) {
  const columns = [
    { title: "名稱", dataIndex: "name", key: "name" },
    { title: "Label 值", dataIndex: "labelValue", key: "labelValue" },
    {
      title: "Memory Limit",
      dataIndex: "memoryLimit",
      key: "memoryLimit",
      render: (v) => <Tag color="blue">{v}</Tag>,
    },
    {
      title: "Namespace 範圍",
      dataIndex: "namespaces",
      key: "namespaces",
      render: (ns) => ns.map((n) => <Tag key={n}>{n}</Tag>),
    },
    {
      title: "操作",
      key: "action",
      render: (_, record) => (
        <Space>
          <Button icon={<EditOutlined />} size="small" onClick={() => onEdit(record)}>
            編輯
          </Button>
          <Popconfirm title={`確定刪除「${record.name}」？`} onConfirm={() => onDelete(record.name)} okText="確定" cancelText="取消">
            <Button icon={<DeleteOutlined />} size="small" danger>
              刪除
            </Button>
          </Popconfirm>
        </Space>
      ),
    },
  ];

  return <Table columns={columns} dataSource={rules} rowKey="name" pagination={false} />;
}

import React, { useEffect } from "react";
import { Form, Input, Button, Card, Space } from "antd";

export default function RuleForm({ initial, onSubmit, onCancel }) {
  const [form] = Form.useForm();
  const isEditing = initial && initial.name;

  useEffect(() => {
    if (initial) {
      form.setFieldsValue({
        name: initial.name || "",
        labelValue: initial.labelValue || "",
        memoryLimit: initial.memoryLimit || "",
        namespaces: (initial.namespaces || []).join(", "),
      });
    } else {
      form.resetFields();
    }
  }, [initial, form]);

  const handleFinish = (values) => {
    onSubmit({
      ...values,
      namespaces: values.namespaces.split(",").map((s) => s.trim()).filter(Boolean),
    });
  };

  return (
    <Card title={isEditing ? "編輯規則" : "新增規則"} style={{ marginBottom: 24 }} size="small">
      <Form form={form} layout="inline" onFinish={handleFinish}>
        <Form.Item name="name" label="名稱" rules={[{ required: true, pattern: /^[a-z0-9-]+$/, message: "僅允許小寫英數與 -" }]}>
          <Input disabled={isEditing} placeholder="frontend" />
        </Form.Item>
        <Form.Item name="labelValue" label="Label 值" rules={[{ required: true }]}>
          <Input placeholder="frontend" />
        </Form.Item>
        <Form.Item name="memoryLimit" label="Memory Limit" rules={[{ required: true, pattern: /^\d+(Mi|Gi)$/, message: "格式如 256Mi" }]}>
          <Input placeholder="256Mi" />
        </Form.Item>
        <Form.Item name="namespaces" label="Namespace" rules={[{ required: true }]}>
          <Input placeholder="app-web-*" />
        </Form.Item>
        <Form.Item>
          <Space>
            <Button type="primary" htmlType="submit">{isEditing ? "更新" : "建立"}</Button>
            {onCancel && <Button onClick={onCancel}>取消</Button>}
          </Space>
        </Form.Item>
      </Form>
    </Card>
  );
}

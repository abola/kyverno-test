import React, { useState, useEffect } from "react";
import { Spin, Alert, Typography } from "antd";
import { getControllerStatus, getAllPolicies } from "../api";
import HealthBadge from "../components/HealthBadge";
import PolicyTable from "../components/PolicyTable";

const { Title } = Typography;

export default function StatusPage() {
  const [status, setStatus] = useState(null);
  const [policies, setPolicies] = useState([]);
  const [error, setError] = useState(null);

  useEffect(() => {
    Promise.all([getControllerStatus(), getAllPolicies()])
      .then(([s, p]) => { setStatus(s); setPolicies(p); })
      .catch((e) => setError(e.message));
  }, []);

  if (error) return <Alert type="error" message="錯誤" description={error} showIcon />;
  if (!status) return <Spin tip="載入中..." size="large"><div style={{ padding: 50 }} /></Spin>;

  return (
    <div>
      <Title level={3}>狀態總覽</Title>
      <HealthBadge healthy={status.healthy} deployments={status.deployments} />
      <PolicyTable policies={policies} />
    </div>
  );
}

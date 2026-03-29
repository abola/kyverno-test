import React, { useState, useEffect } from "react";
import { getControllerStatus, getAllPolicies } from "../api";
import HealthBadge from "../components/HealthBadge";
import PolicyTable from "../components/PolicyTable";

export default function StatusPage() {
  const [status, setStatus] = useState(null);
  const [policies, setPolicies] = useState([]);
  const [error, setError] = useState(null);

  useEffect(() => {
    Promise.all([getControllerStatus(), getAllPolicies()])
      .then(([s, p]) => { setStatus(s); setPolicies(p); })
      .catch((e) => setError(e.message));
  }, []);

  if (error) return <div style={{ color: "red" }}>錯誤：{error}</div>;
  if (!status) return <div>載入中...</div>;

  return (
    <div>
      <h2>狀態總覽</h2>
      <HealthBadge healthy={status.healthy} deployments={status.deployments} />
      <PolicyTable policies={policies} />
    </div>
  );
}

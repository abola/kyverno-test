import React, { useState, useEffect } from "react";
import { Alert, Typography } from "antd";
import { getReports } from "../api";
import ReportTable from "../components/ReportTable";

const { Title } = Typography;

export default function ReportsPage() {
  const [reports, setReports] = useState([]);
  const [filter, setFilter] = useState({ policy: "", namespace: "" });
  const [error, setError] = useState(null);

  useEffect(() => {
    getReports().then(setReports).catch((e) => setError(e.message));
  }, []);

  if (error) return <Alert type="error" message="錯誤" description={error} showIcon />;

  return (
    <div>
      <Title level={3}>違規報告</Title>
      <ReportTable reports={reports} filter={filter} onFilterChange={setFilter} />
    </div>
  );
}

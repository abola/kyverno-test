import React, { useState, useEffect } from "react";
import { getReports } from "../api";
import ReportTable from "../components/ReportTable";

export default function ReportsPage() {
  const [reports, setReports] = useState([]);
  const [filter, setFilter] = useState({ policy: "", namespace: "" });
  const [error, setError] = useState(null);

  useEffect(() => {
    getReports().then(setReports).catch((e) => setError(e.message));
  }, []);

  if (error) return <div style={{ color: "red" }}>錯誤：{error}</div>;

  return (
    <div>
      <h2>違規報告</h2>
      <ReportTable reports={reports} filter={filter} onFilterChange={setFilter} />
    </div>
  );
}

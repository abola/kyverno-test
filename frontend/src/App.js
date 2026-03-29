import React from "react";
import { BrowserRouter, Routes, Route, NavLink } from "react-router-dom";
import StatusPage from "./pages/StatusPage";
import RulesPage from "./pages/RulesPage";
import ReportsPage from "./pages/ReportsPage";

function App() {
  return (
    <BrowserRouter>
      <div style={{ display: "flex", minHeight: "100vh" }}>
        <nav style={{ width: 200, padding: 16, borderRight: "1px solid #ddd" }}>
          <h3>Kyverno 管理</h3>
          <ul style={{ listStyle: "none", padding: 0 }}>
            <li><NavLink to="/">狀態總覽</NavLink></li>
            <li><NavLink to="/rules">規則管理</NavLink></li>
            <li><NavLink to="/reports">違規報告</NavLink></li>
          </ul>
        </nav>
        <main style={{ flex: 1, padding: 24 }}>
          <Routes>
            <Route path="/" element={<StatusPage />} />
            <Route path="/rules" element={<RulesPage />} />
            <Route path="/reports" element={<ReportsPage />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
}

export default App;

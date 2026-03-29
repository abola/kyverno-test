import React from "react";
import { BrowserRouter, Routes, Route, useNavigate, useLocation } from "react-router-dom";
import { Layout, Menu } from "antd";
import { DashboardOutlined, SettingOutlined, WarningOutlined } from "@ant-design/icons";
import StatusPage from "./pages/StatusPage";
import RulesPage from "./pages/RulesPage";
import ReportsPage from "./pages/ReportsPage";

const { Sider, Content } = Layout;

const menuItems = [
  { key: "/", icon: <DashboardOutlined />, label: "狀態總覽" },
  { key: "/rules", icon: <SettingOutlined />, label: "規則管理" },
  { key: "/reports", icon: <WarningOutlined />, label: "違規報告" },
];

function AppLayout() {
  const navigate = useNavigate();
  const location = useLocation();

  return (
    <Layout style={{ minHeight: "100vh" }}>
      <Sider breakpoint="lg" collapsedWidth="80">
        <div style={{ color: "#fff", textAlign: "center", padding: "16px 0", fontSize: 16, fontWeight: "bold" }}>
          Kyverno 管理
        </div>
        <Menu
          theme="dark"
          mode="inline"
          selectedKeys={[location.pathname]}
          items={menuItems}
          onClick={({ key }) => navigate(key)}
        />
      </Sider>
      <Layout>
        <Content style={{ margin: 24, padding: 24, background: "#fff", borderRadius: 8 }}>
          <Routes>
            <Route path="/" element={<StatusPage />} />
            <Route path="/rules" element={<RulesPage />} />
            <Route path="/reports" element={<ReportsPage />} />
          </Routes>
        </Content>
      </Layout>
    </Layout>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <AppLayout />
    </BrowserRouter>
  );
}

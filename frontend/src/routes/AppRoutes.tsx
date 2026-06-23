import { Routes, Route, Navigate } from "react-router-dom";

import { DashboardPage } from "../pages/DashboardPage";
import { CreateCreativePage } from "../pages/CreateCreativePage";
import { CreativeDetailPage } from "../pages/CreativeDetailPage";
import { ReportPage } from "../pages/ReportPage";

export function AppRoutes() {
  return (
    <Routes>
      <Route path="/" element={<DashboardPage />} />
      <Route path="/creatives/new" element={<CreateCreativePage />} />
      <Route path="/creatives/:id" element={<CreativeDetailPage />} />
      <Route path="/creatives/:id/report" element={<ReportPage />} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

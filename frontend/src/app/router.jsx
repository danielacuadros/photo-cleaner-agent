import { Navigate, Route, Routes } from "react-router-dom";
import { AppLayout } from "../shared/components/layout/AppLayout";
import { ScanConfigPage } from "../features/scan-config/ScanConfigPage";
import { ResultsPage } from "../features/results/ResultsPage";
import { RecycleBinPage } from "../features/recycle-bin/RecycleBinPage";

export function AppRouter() {
  return (
    <Routes>
      <Route element={<AppLayout />}>
        <Route path="/" element={<Navigate to="/scan" replace />} />
        <Route path="/scan" element={<ScanConfigPage />} />
        <Route path="/results" element={<ResultsPage />} />
        <Route path="/recycle-bin" element={<RecycleBinPage />} />
      </Route>
      <Route path="*" element={<Navigate to="/scan" replace />} />
    </Routes>
  );
}

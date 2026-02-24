import { createContext, useContext, useMemo, useState } from "react";

const AppStateContext = createContext(null);

export function AppStateProvider({ children }) {
  const [baseDir, setBaseDir] = useState("");
  const [latestRunId, setLatestRunId] = useState("");
  const [latestRunSummary, setLatestRunSummary] = useState(null);

  const value = useMemo(
    () => ({
      baseDir,
      setBaseDir,
      latestRunId,
      setLatestRunId,
      latestRunSummary,
      setLatestRunSummary
    }),
    [baseDir, latestRunId, latestRunSummary]
  );

  return <AppStateContext.Provider value={value}>{children}</AppStateContext.Provider>;
}

export function useAppState() {
  const context = useContext(AppStateContext);
  if (!context) {
    throw new Error("useAppState must be used inside AppStateProvider");
  }
  return context;
}

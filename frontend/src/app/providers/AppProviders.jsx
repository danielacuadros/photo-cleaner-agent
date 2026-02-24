import { AppStateProvider } from "../context/AppStateContext";

export function AppProviders({ children }) {
  return <AppStateProvider>{children}</AppStateProvider>;
}

import { useTranslation } from "react-i18next";

export function LoadingSpinner({ label }) {
  const { t } = useTranslation();
  return (
    <div className="loading-wrap" role="status" aria-live="polite">
      <span className="spinner" />
      <span>{label || t("common.loading")}</span>
    </div>
  );
}

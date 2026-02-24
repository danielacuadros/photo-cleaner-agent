import { useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { runScan } from "../../shared/api/scanApi";
import { useAsync } from "../../shared/hooks/useAsync";
import { ErrorBanner } from "../../shared/components/common/ErrorBanner";
import { LoadingSpinner } from "../../shared/components/common/LoadingSpinner";
import { useAppState } from "../../app/context/AppStateContext";

export function ScanConfigPage() {
  const { t } = useTranslation();
  const navigate = useNavigate();
  const { baseDir, setBaseDir, setLatestRunId, latestRunSummary, setLatestRunSummary } = useAppState();

  const [mode, setMode] = useState("copy");
  const [phashThreshold, setPhashThreshold] = useState(0);
  const [sourceDirsText, setSourceDirsText] = useState(baseDir || "");

  const { execute, loading, error } = useAsync(runScan);

  const modeOptions = useMemo(() => ["copy", "move", "delete"], []);

  const handleSubmit = async (event) => {
    event.preventDefault();

    const sourceDirs = sourceDirsText
      .split("\n")
      .map((item) => item.trim())
      .filter(Boolean);

    if (!baseDir.trim()) {
      return;
    }

    const payload = {
      base_dir: baseDir.trim(),
      source_dirs: sourceDirs.length > 0 ? sourceDirs : [baseDir.trim()],
      mode,
      phash_threshold: Number(phashThreshold) || 0
    };

    try {
      const result = await execute(payload);
      setLatestRunId(result.run_id);
      setLatestRunSummary(result);
      navigate(`/results?runId=${encodeURIComponent(result.run_id)}`);
    } catch {
      return;
    }
  };

  return (
    <section className="page-block">
      <div className="section-header">
        <h2>{t("scan.title")}</h2>
        <p>{t("scan.description")}</p>
      </div>

      <ErrorBanner message={error} />

      <form className="panel form-grid" onSubmit={handleSubmit}>
        <label className="form-field">
          <span>{t("common.baseDir")}</span>
          <input
            type="text"
            value={baseDir}
            onChange={(event) => setBaseDir(event.target.value)}
            placeholder="C:\\photos"
            required
          />
        </label>

        <label className="form-field">
          <span>{t("scan.sourceDirs")}</span>
          <textarea
            value={sourceDirsText}
            onChange={(event) => setSourceDirsText(event.target.value)}
            rows={4}
            placeholder={"C:\\photos\\phone\nC:\\photos\\camera"}
          />
        </label>

        <div className="form-row">
          <label className="form-field">
            <span>{t("scan.mode")}</span>
            <select value={mode} onChange={(event) => setMode(event.target.value)}>
              {modeOptions.map((item) => (
                <option key={item} value={item}>
                  {t(`scan.modes.${item}`)}
                </option>
              ))}
            </select>
          </label>

          <label className="form-field">
            <span>{t("scan.threshold")}</span>
            <input
              type="number"
              min={0}
              max={64}
              value={phashThreshold}
              onChange={(event) => setPhashThreshold(event.target.value)}
            />
          </label>
        </div>

        <div className="actions-row">
          <button className="btn btn-primary" type="submit" disabled={loading}>
            {loading ? t("scan.running") : t("scan.runButton")}
          </button>
        </div>
      </form>

      {loading ? <LoadingSpinner /> : null}

      {latestRunSummary ? (
        <div className="panel inline-summary">
          <strong>{t("scan.lastRun")}:</strong> {latestRunSummary.run_id}
        </div>
      ) : null}
    </section>
  );
}

import { useEffect, useMemo, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { getScanByRunId } from "../../shared/api/scanApi";
import { useAsync } from "../../shared/hooks/useAsync";
import { ErrorBanner } from "../../shared/components/common/ErrorBanner";
import { LoadingSpinner } from "../../shared/components/common/LoadingSpinner";
import { EmptyState } from "../../shared/components/common/EmptyState";
import { countOrZero, formatDateTime } from "../../shared/utils/formatters";
import { useAppState } from "../../app/context/AppStateContext";

export function ResultsPage() {
  const { t } = useTranslation();
  const [searchParams] = useSearchParams();
  const { latestRunId, setLatestRunId } = useAppState();
  const queryRunId = searchParams.get("runId") || "";

  const [runIdInput, setRunIdInput] = useState(queryRunId || latestRunId || "");
  const [runData, setRunData] = useState(null);

  const { execute, loading, error, setError } = useAsync(getScanByRunId);

  useEffect(() => {
    if (queryRunId) {
      setRunIdInput(queryRunId);
      handleLoad(queryRunId);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [queryRunId]);

  const summaryCards = useMemo(() => {
    const totals = runData?.totals || {};
    return [
      { label: t("results.summary.total"), value: countOrZero(totals.scanned) },
      { label: t("results.summary.unique"), value: countOrZero(totals.clean) },
      { label: t("results.summary.duplicates"), value: countOrZero(totals.duplicates) },
      { label: t("results.summary.screenshots"), value: countOrZero(totals.screenshots) }
    ];
  }, [runData, t]);

  async function handleLoad(forcedRunId) {
    const runId = (forcedRunId || runIdInput).trim();
    if (!runId) {
      setError("Run ID is required");
      return;
    }

    try {
      const response = await execute(runId);
      setRunData(response);
      setLatestRunId(response.run_id);
    } catch {
      return;
    }
  }

  return (
    <section className="page-block">
      <div className="section-header">
        <h2>{t("results.title")}</h2>
        <p>{t("results.description")}</p>
      </div>

      <div className="panel">
        <div className="form-row">
          <label className="form-field">
            <span>{t("common.runId")}</span>
            <input
              type="text"
              value={runIdInput}
              onChange={(event) => setRunIdInput(event.target.value)}
              placeholder="e.g. 0f7fb7f5f67f418a9f..."
            />
          </label>
        </div>
        <div className="actions-row">
          <button type="button" className="btn btn-primary" onClick={() => handleLoad()} disabled={loading}>
            {t("results.loadRun")}
          </button>
          <button
            type="button"
            className="btn btn-secondary"
            disabled={loading || !latestRunId}
            onClick={() => handleLoad(latestRunId)}
          >
            {t("results.loadLatest")}
          </button>
        </div>
      </div>

      <ErrorBanner message={error} />
      {loading ? <LoadingSpinner /> : null}

      {!loading && !runData ? (
        <EmptyState title={t("results.emptyTitle")} description={t("results.emptyDescription")} />
      ) : null}

      {runData ? (
        <>
          <div className="stats-grid">
            {summaryCards.map((card) => (
              <article className="stat-card" key={card.label}>
                <span>{card.label}</span>
                <strong>{card.value}</strong>
              </article>
            ))}
          </div>

          <div className="panel run-meta">
            <p>
              <strong>{t("common.runId")}:</strong> {runData.run_id}
            </p>
            <p>
              <strong>{t("common.baseDir")}:</strong> {runData.base_dir}
            </p>
            <p>
              <strong>Started:</strong> {formatDateTime(runData.started_at)}
            </p>
            <p>
              <strong>Finished:</strong> {formatDateTime(runData.finished_at)}
            </p>
          </div>

          <div className="panel table-wrap">
            <table>
              <thead>
                <tr>
                  <th>{t("results.table.source")}</th>
                  <th>{t("results.table.category")}</th>
                  <th>{t("results.table.action")}</th>
                  <th>{t("results.table.reason")}</th>
                  <th>{t("results.table.output")}</th>
                </tr>
              </thead>
              <tbody>
                {runData.items?.map((item) => (
                  <tr key={`${item.source_path}_${item.output_path || "no-output"}`}>
                    <td>{item.source_path}</td>
                    <td>{item.category}</td>
                    <td>{item.action}</td>
                    <td>{item.reason || "-"}</td>
                    <td>{item.output_path || "-"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      ) : null}
    </section>
  );
}

import { useMemo, useState } from "react";
import { useTranslation } from "react-i18next";
import { emptyRecycleBin, listRecycleBin, restoreRecycleBinItem } from "../../shared/api/recycleBinApi";
import { useAsync } from "../../shared/hooks/useAsync";
import { ErrorBanner } from "../../shared/components/common/ErrorBanner";
import { LoadingSpinner } from "../../shared/components/common/LoadingSpinner";
import { EmptyState } from "../../shared/components/common/EmptyState";
import { ConfirmDialog } from "../../shared/components/common/ConfirmDialog";
import { formatDateTime } from "../../shared/utils/formatters";
import { useAppState } from "../../app/context/AppStateContext";

export function RecycleBinPage() {
  const { t } = useTranslation();
  const { baseDir, setBaseDir } = useAppState();

  const [items, setItems] = useState([]);
  const [confirmOpen, setConfirmOpen] = useState(false);
  const [actionMessage, setActionMessage] = useState("");

  const loadAsync = useAsync(listRecycleBin);
  const restoreAsync = useAsync(restoreRecycleBinItem);
  const emptyAsync = useAsync(emptyRecycleBin);

  const busy = loadAsync.loading || restoreAsync.loading || emptyAsync.loading;
  const error = loadAsync.error || restoreAsync.error || emptyAsync.error;

  const hasItems = useMemo(() => Array.isArray(items) && items.length > 0, [items]);

  const handleLoad = async () => {
    if (!baseDir.trim()) {
      return;
    }
    try {
      const response = await loadAsync.execute(baseDir.trim());
      setItems(response.items || []);
    } catch {
      return;
    }
  };

  const handleRestore = async (itemId) => {
    const restoreTo = window.prompt("Optional restore path (leave empty for original):", "");
    const payload = {
      base_dir: baseDir.trim(),
      item_id: itemId
    };
    if (restoreTo && restoreTo.trim()) {
      payload.restore_to = restoreTo.trim();
    }

    try {
      await restoreAsync.execute(payload);
      setActionMessage(`Item ${itemId} restored`);
      await handleLoad();
    } catch {
      return;
    }
  };

  const handleEmpty = async () => {
    try {
      await emptyAsync.execute({
        base_dir: baseDir.trim(),
        confirm: true
      });
      setActionMessage("Recycle bin emptied");
      setConfirmOpen(false);
      await handleLoad();
    } catch {
      return;
    }
  };

  return (
    <section className="page-block">
      <div className="section-header">
        <h2>{t("recycleBin.title")}</h2>
        <p>{t("recycleBin.description")}</p>
      </div>

      <div className="panel">
        <div className="form-row">
          <label className="form-field">
            <span>{t("common.baseDir")}</span>
            <input
              type="text"
              value={baseDir}
              onChange={(event) => setBaseDir(event.target.value)}
              placeholder="C:\\photos"
            />
          </label>
        </div>
        <div className="actions-row">
          <button className="btn btn-primary" type="button" onClick={handleLoad} disabled={busy || !baseDir.trim()}>
            {t("recycleBin.loadButton")}
          </button>
          <button
            className="btn btn-danger"
            type="button"
            onClick={() => setConfirmOpen(true)}
            disabled={busy || !baseDir.trim() || !hasItems}
          >
            {t("recycleBin.empty")}
          </button>
        </div>
      </div>

      <ErrorBanner message={error} />
      {actionMessage ? <div className="alert alert-success">{actionMessage}</div> : null}
      {busy ? <LoadingSpinner /> : null}

      {!busy && !hasItems ? (
        <EmptyState title={t("recycleBin.emptyStateTitle")} description={t("recycleBin.emptyStateDescription")} />
      ) : null}

      {hasItems ? (
        <div className="panel table-wrap">
          <table>
            <thead>
              <tr>
                <th>{t("recycleBin.table.id")}</th>
                <th>{t("recycleBin.table.originalPath")}</th>
                <th>{t("recycleBin.table.binPath")}</th>
                <th>{t("recycleBin.table.deletedAt")}</th>
                <th>{t("recycleBin.table.actions")}</th>
              </tr>
            </thead>
            <tbody>
              {items.map((item) => (
                <tr key={item.item_id}>
                  <td>{item.item_id}</td>
                  <td>{item.original_path}</td>
                  <td>{item.bin_path}</td>
                  <td>{formatDateTime(item.deleted_at)}</td>
                  <td>
                    <button
                      type="button"
                      className="btn btn-secondary btn-small"
                      onClick={() => handleRestore(item.item_id)}
                      disabled={busy}
                    >
                      {t("recycleBin.restore")}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : null}

      <ConfirmDialog
        open={confirmOpen}
        title={t("recycleBin.emptyConfirmTitle")}
        description={t("recycleBin.emptyConfirmDescription")}
        onConfirm={handleEmpty}
        onCancel={() => setConfirmOpen(false)}
      />
    </section>
  );
}

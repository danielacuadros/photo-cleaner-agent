import { NavLink } from "react-router-dom";
import { useTranslation } from "react-i18next";

export function Sidebar() {
  const { t } = useTranslation();

  return (
    <aside className="sidebar">
      <div className="sidebar-brand">
        <span className="brand-dot" />
        <span>{t("app.title")}</span>
      </div>
      <nav className="sidebar-nav">
        <NavLink to="/scan" className={({ isActive }) => navClassName(isActive)}>
          {t("nav.scan")}
        </NavLink>
        <NavLink to="/results" className={({ isActive }) => navClassName(isActive)}>
          {t("nav.results")}
        </NavLink>
        <NavLink to="/recycle-bin" className={({ isActive }) => navClassName(isActive)}>
          {t("nav.recycleBin")}
        </NavLink>
      </nav>
    </aside>
  );
}

function navClassName(isActive) {
  return isActive ? "sidebar-link active" : "sidebar-link";
}

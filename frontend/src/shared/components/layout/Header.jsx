import { useTranslation } from "react-i18next";
import { LanguageSwitcher } from "../common/LanguageSwitcher";

export function Header() {
  const { t } = useTranslation();

  return (
    <header className="topbar">
      <div>
        <h1 className="page-title">{t("app.title")}</h1>
        <p className="page-subtitle">{t("app.subtitle")}</p>
      </div>
      <LanguageSwitcher />
    </header>
  );
}

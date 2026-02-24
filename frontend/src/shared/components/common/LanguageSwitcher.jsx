import { useTranslation } from "react-i18next";

export function LanguageSwitcher() {
  const { i18n, t } = useTranslation();

  const handleChange = (event) => {
    i18n.changeLanguage(event.target.value);
  };

  return (
    <label className="language-switcher">
      <span>{t("app.language")}</span>
      <select value={i18n.language} onChange={handleChange}>
        <option value="en">EN</option>
        <option value="es">ES</option>
      </select>
    </label>
  );
}

export function formatDateTime(isoDate) {
  if (!isoDate) return "-";
  const parsed = new Date(isoDate);
  if (Number.isNaN(parsed.getTime())) return isoDate;
  return parsed.toLocaleString();
}

export function countOrZero(value) {
  if (typeof value !== "number") return 0;
  return value;
}

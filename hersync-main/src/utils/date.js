// utils/date.js
// Utility to format a date string to '20 Jan 2025' format

export function formatReadableDate(dateStr) {
  if (!dateStr) return "—";
  const date = new Date(dateStr);
  if (isNaN(date)) return dateStr;
  // Format: 7 Nov 2025 (no leading zero)
  const day = date.getDate();
  const month = date.toLocaleString("en-GB", { month: "short" });
  const year = date.getFullYear();
  return `${day} ${month} ${year}`;
}

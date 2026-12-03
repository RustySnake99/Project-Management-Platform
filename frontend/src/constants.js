export const STATUS_OPTIONS = [
    {value: "todo", label: "Todo"},
    {value: "in_progress", label: "In Progress"},
    {value: "completed", label: "Completed"},
];
export const PRIORITY_OPTIONS = [
    {value: "low", label: "Low"},
    {value: "medium", label: "Medium"},
    {value: "high", label: "High"},
];
export const PROJECT_STATUS_OPTIONS = [
    {value: "active", label: "Active"},
    {value: "archived", label: "Archived"},
];

export function formatDateTime(value) {
    if (!value) return "-";
    const hasZone = /([zZ]|[+-]\d{2}:?\d{2})$/.test(value);
    return new Date(hasZone ? value : value + "Z").toLocaleString("en-IN", {timeZone: "Asia/Kolkata"});
}
export function formatDate(value) {
    if (!value) return "-";
    return new Date(value + "T00:00:00").toLocaleDateString("en-IN");
}
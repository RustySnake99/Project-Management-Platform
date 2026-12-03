const LABELS = {
    todo: "Todo", in_progress: "In Progress", completed: "Completed",
    low: "Low", medium: "Medium", high: "High",
    active: "Active", archived: "Archived",
};

export default function Badge({ value }) {
    return <span className={`badge badge-${value}`}>{LABELS[value] || value}</span>;
}
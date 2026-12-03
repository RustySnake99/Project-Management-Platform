import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import api, { getErrorMessage } from "../api/client";
import { useAuth } from "../context/AuthContext";
import Alert from "../components/Alert";
import EmptyState from "../components/EmptyState";
import Spinner from "../components/Spinner";

const CARDS = [
    ["total_projects", "Total Projects"],
    ["active_projects", "Active Projects"],
    ["total_tasks", "Total Tasks"],
    ["completed_tasks", "Completed Tasks"],
    ["pending_tasks", "Pending Tasks"],
];

export default function Dashboard() {
    const { user } = useAuth();
    const [stats, setStats] = useState(null);
    const [error, setError] = useState("");
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        api
            .get("/dashboard/stats")
            .then((response) => setStats(response.data))
            .catch((error) => setError(getErrorMessage(error)))
            .finally(() => setLoading(false));
    }, []);

    if (loading) return <Spinner label="Loading dashboard..." />;

    return (
        <>
            <h1>Welcome, {user.name}!</h1>
            <Alert>{error}</Alert>
            {stats && stats.total_projects === 0 ? (
                <EmptyState
                    title="No projects yet"
                    message="Create your first project to start tracking tasks."
                >
                    <Link to="/projects" className="btn btn-primary">Go to projects</Link>
                </EmptyState>
            ) : (
                stats && (
                    <div className="stats-grid">
                        {CARDS.map(([key, label]) => (
                            <div className="card stat-card" key={key}>
                                <span className="stat-value">{stats[key]}</span>
                                <span className="muted">{label}</span>
                            </div>
                        ))}
                    </div>
                )
            )}
        </>
    );
}
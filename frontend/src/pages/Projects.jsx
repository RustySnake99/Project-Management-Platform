import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import api, { getErrorMessage } from "../api/client";
import { PROJECT_STATUS_OPTIONS } from "../constants";
import { useAuth } from "../context/AuthContext";
import useDebounce from "../hooks/useDebounce";
import Alert from "../components/Alert";
import Badge from "../components/Badge";
import EmptyState from "../components/EmptyState";
import Modal from "../components/Modal";
import Pagination from "../components/Pagination";
import ProjectForm from "../components/ProjectForm";
import Spinner from "../components/Spinner";

export default function Projects() {
    const { user } = useAuth();
    const navigate = useNavigate();
    const [data, setData] = useState(null);
    const [page, setPage] = useState(1);
    const [search, setSearch] = useState("");
    const [status, setStatus] = useState("");
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");
    const [showCreate, setShowCreate] = useState(false);
    const debouncedSearch = useDebounce(search);

    useEffect(() => {
        let cancelled = false;
        setLoading(true);
        const params = { page, page_size: 10 };
        if (debouncedSearch.trim()) params.search = debouncedSearch.trim();
        if (status) params.status = status;

        api
            .get("/projects", { params }).then((res) => {
                if (cancelled) return;
                setData(res.data);
                setError("");
            }).catch((err) => {
                if (!cancelled) setError(getErrorMessage(err));
            }).finally(() => {
                if (!cancelled) setLoading(false);
            });
        return () => {
            cancelled = true;
        };
    }, [page, debouncedSearch, status]);

    const createProject = async (payload) => {
        const { data: created } = await api.post("/projects", payload);
        navigate(`/projects/${created.id}`);
    };

    const hasFilters = debouncedSearch.trim() || status;

    return (
        <>
            <div className="page-header">
                <h1 style={{ margin: 0 }}>Projects</h1>
                <button className="btn btn-primary" onClick={() => setShowCreate(true)}>New project</button>
            </div>

            <div className="toolbar">
                <input
                    placeholder="Search projects..."
                    value={search}
                    onChange={(e) => { setSearch(e.target.value); setPage(1); }}
                />
                <select value={status} onChange={(e) => { setStatus(e.target.value); setPage(1); }}>
                    <option value="">All statuses</option>
                    {PROJECT_STATUS_OPTIONS.map((o) => (
                        <option key={o.value} value={o.value}>{o.label}</option>
                    ))}
                </select>
            </div>

            <Alert>{error}</Alert>
            {loading && !data ? (
                <Spinner label="Loading projects..." />
            ) : data && data.items.length === 0 ? (
                <EmptyState
                    title={hasFilters ? "No matching projects" : "No projects yet"}
                    message={hasFilters ? "Try a different search or filter." : "Create a project to get started."}
                />
            ) : (
                data && (
                    <div className="list" style={{ opacity: loading ? 0.6 : 1 }}>
                        {data.items.map((p) => (
                            <div className="card list-item" key={p.id}>
                                <div>
                                    <Link to={`/projects/${p.id}`}><strong>{p.name}</strong></Link>
                                    {p.description && <div className="muted">{p.description.slice(0, 120)}</div>}
                                </div>
                                <div style={{ display: "flex", gap: ".5rem", alignItems: "center" }}>
                                    {p.owner_id === user.id && <span className="muted">Owner</span>}
                                    <Badge value={p.status} />
                                </div>
                            </div>
                        ))}
                    </div>
                )
            )}
            {data && <Pagination page={data.page} totalPages={data.total_pages} onChange={setPage} />}

            {showCreate && (
                <Modal title="New project" onClose={() => setShowCreate(false)}>
                    <ProjectForm submitLabel="Create" onSubmit={createProject} onCancel={() => setShowCreate(false)} />
                </Modal>
            )}
        </>
    );
}
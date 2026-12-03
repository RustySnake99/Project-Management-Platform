import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import api, { getErrorMessage } from "../api/client";
import { PRIORITY_OPTIONS, STATUS_OPTIONS, formatDate } from "../constants";
import { useAuth } from "../context/AuthContext";
import useDebounce from "../hooks/useDebounce";
import Alert from "../components/Alert";
import Badge from "../components/Badge";
import EmptyState from "../components/EmptyState";
import Modal from "../components/Modal";
import Pagination from "../components/Pagination";
import ProjectForm from "../components/ProjectForm";
import Spinner from "../components/Spinner";
import TaskForm from "../components/TaskForm";

function MembersCard({ project, isOwner, onChanged, onProjectUpdated }) {
    const [email, setEmail] = useState("");
    const [error, setError] = useState("");
    const [adding, setAdding] = useState(false);

    const addMember = async (e) => {
        e.preventDefault();
        setError("");
        if (!email.trim()) return setError("Enter the member's email");
        setAdding(true);
        try {
            const { data } = await api.post(`/projects/${project.id}/members`, { email: email.trim() });
            onProjectUpdated(data);
            setEmail("");
        } catch (err) {
            setError(getErrorMessage(err));
        } finally {
            setAdding(false);
        }
    };

    const removeMember = async (member) => {
        if (!window.confirm(`Remove ${member.name} from this project?`)) return;
        setError("");
        try {
            await api.delete(`/projects/${project.id}/members/${member.user_id}`);
            onChanged();
        } catch (err) {
            setError(getErrorMessage(err));
        }
    };

    return (
        <div className="card" style={{ marginBottom: "1.5rem" }}>
            <h2 style={{ marginTop: 0 }}>Members ({project.members.length})</h2>
            <Alert>{error}</Alert>
            <div className="list">
                {project.members.map((m) => (
                    <div className="list-item" key={m.user_id}>
                        <span>
                            {m.name} <span className="muted">({m.email})</span>
                            {m.user_id === project.owner_id && <> <Badge value="active" /> <span className="muted">owner</span></>}
                        </span>
                        {isOwner && m.user_id !== project.owner_id && (
                            <button className="btn btn-secondary btn-sm" onClick={() => removeMember(m)}>Remove</button>
                        )}
                    </div>
                ))}
            </div>
            {isOwner && (
                <form onSubmit={addMember} className="toolbar" style={{ marginTop: "1rem", marginBottom: 0 }}>
                    <input type="email" placeholder="Add member by email" value={email} onChange={(e) => setEmail(e.target.value)} />
                    <button className="btn btn-primary" disabled={adding}>{adding ? "Adding..." : "Add"}</button>
                </form>
            )}
        </div>
    );
}

function TasksSection({ project, user }) {
    const [data, setData] = useState(null);
    const [page, setPage] = useState(1);
    const [search, setSearch] = useState("");
    const [status, setStatus] = useState("");
    const [priority, setPriority] = useState("");
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");
    const [actionError, setActionError] = useState("");
    const [reloadKey, setReloadKey] = useState(0);
    const [showCreate, setShowCreate] = useState(false);
    const debouncedSearch = useDebounce(search);

    useEffect(() => {
        let cancelled = false;
        setLoading(true);
        const params = { page, page_size: 10 };
        if (debouncedSearch.trim()) params.search = debouncedSearch.trim();
        if (status) params.status = status;
        if (priority) params.priority = priority;

        api.get(`/projects/${project.id}/tasks`, { params }).then((res) => {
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
    }, [project.id, page, debouncedSearch, status, priority, reloadKey]);

    const canEdit = (t) => t.created_by_id === user.id || t.assigned_to_id === user.id;

    const changeStatus = async (task, newStatus) => {
        setActionError("");
        try {
            const { data: updated } = await api.put(`/tasks/${task.id}`, { status: newStatus });
            setData((prev) => ({ ...prev, items: prev.items.map((t) => (t.id === updated.id ? updated : t)) }));
        } catch (err) {
            setActionError(getErrorMessage(err)); // e.g. the PBAC message about completion rules
        }
    };

    const createTask = async (payload) => {
        await api.post(`/projects/${project.id}/tasks`, payload);
        setShowCreate(false);
        setPage(1);
        setReloadKey((k) => k + 1);
    };

    const hasFilters = debouncedSearch.trim() || status || priority;

    return (
        <>
            <div className="page-header">
                <h2 style={{ margin: 0 }}>Tasks</h2>
                <button className="btn btn-primary" onClick={() => setShowCreate(true)}>New task</button>
            </div>

            <div className="toolbar">
                <input placeholder="Search tasks..." value={search}
                    onChange={(e) => { setSearch(e.target.value); setPage(1); }} />
                <select value={status} onChange={(e) => { setStatus(e.target.value); setPage(1); }}>
                    <option value="">All statuses</option>
                    {STATUS_OPTIONS.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
                </select>
                <select value={priority} onChange={(e) => { setPriority(e.target.value); setPage(1); }}>
                    <option value="">All priorities</option>
                    {PRIORITY_OPTIONS.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
                </select>
            </div>

            <Alert>{error}</Alert>
            <Alert>{actionError}</Alert>

            {loading && !data ? (
                <Spinner label="Loading tasks..." />
            ) : data && data.items.length === 0 ? (
                <EmptyState
                    title={hasFilters ? "No matching tasks" : "No tasks yet"}
                    message={hasFilters ? "Try different filters." : "Create the first task for this project."}
                />
            ) : (
                data && (
                    <div className="list" style={{ opacity: loading ? 0.6 : 1 }}>
                        {data.items.map((t) => (
                            <div className="card list-item" key={t.id}>
                                <div>
                                    <Link to={`/tasks/${t.id}`}><strong>{t.title}</strong></Link>
                                    <div className="muted">
                                        {t.assigned_to ? t.assigned_to.name : "Unassigned"} · Due {formatDate(t.due_date)}
                                    </div>
                                </div>
                                <div style={{ display: "flex", gap: ".5rem", alignItems: "center" }}>
                                    <Badge value={t.priority} />
                                    {canEdit(t) ? (
                                        <select style={{ width: "auto" }} value={t.status}
                                            onChange={(e) => changeStatus(t, e.target.value)}>
                                            {STATUS_OPTIONS.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
                                        </select>
                                    ) : (
                                        <Badge value={t.status} />
                                    )}
                                </div>
                            </div>
                        ))}
                    </div>
                )
            )}
            {data && <Pagination page={data.page} totalPages={data.total_pages} onChange={setPage} />}

            {showCreate && (
                <Modal title="New task" onClose={() => setShowCreate(false)}>
                    <TaskForm members={project.members} submitLabel="Create task"
                        onSubmit={createTask} onCancel={() => setShowCreate(false)} />
                </Modal>
            )}
        </>
    );
}

export default function ProjectDetail() {
    const { projectId } = useParams();
    const { user } = useAuth();
    const navigate = useNavigate();
    const [project, setProject] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");
    const [notice, setNotice] = useState("");
    const [showEdit, setShowEdit] = useState(false);
    const [reloadKey, setReloadKey] = useState(0);

    useEffect(() => {
        let cancelled = false;
        api
            .get(`/projects/${projectId}`).then((res) => {
                if (!cancelled) setProject(res.data);
            }).catch((err) => {
                if (!cancelled) setError(getErrorMessage(err));
            }).finally(() => {
                if (!cancelled) setLoading(false);
            });
        return () => {
            cancelled = true;
        };
    }, [projectId, reloadKey]);

    if (loading) return <Spinner label="Loading project..." />;
    if (error || !project) {
        return (
            <>
                <Alert>{error || "Project not found"}</Alert>
                <Link to="/projects" className="btn btn-secondary">Back to projects</Link>
            </>
        );
    }

    const isOwner = project.owner_id === user.id;

    const saveProject = async (payload) => {
        await api.put(`/projects/${project.id}`, payload);
        setShowEdit(false);
        setNotice("Project updated");
        setReloadKey((k) => k + 1);
    };

    const deleteProject = async () => {
        if (!window.confirm("Delete this project and all of its tasks? This cannot be undone.")) return;
        try {
            await api.delete(`/projects/${project.id}`);
            navigate("/projects");
        } catch (err) {
            setNotice("");
            setError(getErrorMessage(err));
        }
    };

    return (
        <>
            <p><Link to="/projects">← Projects</Link></p>
            <div className="page-header">
                <div>
                    <h1 style={{ margin: 0 }}>{project.name} <Badge value={project.status} /></h1>
                    {project.description && <p className="muted">{project.description}</p>}
                </div>
                {isOwner && (
                    <div style={{ display: "flex", gap: ".5rem" }}>
                        <button className="btn btn-secondary" onClick={() => setShowEdit(true)}>Edit</button>
                        <button className="btn btn-danger" onClick={deleteProject}>Delete</button>
                    </div>
                )}
            </div>
            <Alert type="success">{notice}</Alert>

            <MembersCard project={project} isOwner={isOwner} onChanged={() => setReloadKey((k) => k + 1)} onProjectUpdated={setProject} />
            <TasksSection project={project} user={user} />

            {showEdit && (
                <Modal title="Edit project" onClose={() => setShowEdit(false)}>
                    <ProjectForm initial={project} showStatus submitLabel="Save"
                        onSubmit={saveProject} onCancel={() => setShowEdit(false)} />
                </Modal>
            )}
        </>
    );
}
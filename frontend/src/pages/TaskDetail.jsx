import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import api, { getErrorMessage } from "../api/client";
import { STATUS_OPTIONS, formatDate, formatDateTime } from "../constants";
import { useAuth } from "../context/AuthContext";
import Alert from "../components/Alert";
import Badge from "../components/Badge";
import Modal from "../components/Modal";
import Spinner from "../components/Spinner";
import TaskForm from "../components/TaskForm";

export default function TaskDetail() {
    const { taskId } = useParams();
    const { user } = useAuth();
    const navigate = useNavigate();
    const [task, setTask] = useState(null);
    const [project, setProject] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");
    const [actionError, setActionError] = useState("");
    const [notice, setNotice] = useState("");
    const [showEdit, setShowEdit] = useState(false);

    useEffect(() => {
        let cancelled = false;
        setLoading(true);
        api.get(`/tasks/${taskId}`).then(async (res) => {
                const proj = await api.get(`/projects/${res.data.project_id}`);
                if (cancelled) return;
                setTask(res.data);
                setProject(proj.data);
            }).catch((err) => {
                if (!cancelled) setError(getErrorMessage(err));
            }).finally(() => {
                if (!cancelled) setLoading(false);
            });
        return () => {
            cancelled = true;
        };
    }, [taskId]);

    if (loading) return <Spinner label="Loading task..." />;
    if (error || !task || !project) {
        return (
            <>
                <Alert>{error || "Task not found"}</Alert>
                <Link to="/projects" className="btn btn-secondary">Back to projects</Link>
            </>
        );
    }

    const isOwner = project.owner_id === user.id;
    const canEdit = task.created_by_id === user.id || task.assigned_to_id === user.id;
    const canDelete = isOwner && task.status === "todo";
    const creator = project.members.find((m) => m.user_id === task.created_by_id);

    const changeStatus = async (newStatus) => {
        setActionError("");
        setNotice("");
        try {
            const { data } = await api.put(`/tasks/${task.id}`, { status: newStatus });
            setTask(data);
            setNotice("Status updated");
        } catch (err) {
            setActionError(getErrorMessage(err));
        }
    };

    const saveEdit = async (payload) => {
        const { data } = await api.put(`/tasks/${task.id}`, payload);
        setTask(data);
        setShowEdit(false);
        setNotice("Task updated");
    };

    const deleteTask = async () => {
        if (!window.confirm("Delete this task?")) return;
        setActionError("");
        try {
            await api.delete(`/tasks/${task.id}`);
            navigate(`/projects/${project.id}`);
        } catch (err) {
            setActionError(getErrorMessage(err));
        }
    };

    return (
        <>
            <p><Link to={`/projects/${project.id}`}>← {project.name}</Link></p>
            <div className="card">
                <div className="page-header">
                    <h1 style={{ margin: 0 }}>{task.title}</h1>
                    <div style={{ display: "flex", gap: ".5rem" }}>
                        {canEdit && <button className="btn btn-secondary" onClick={() => setShowEdit(true)}>Edit</button>}
                        {isOwner && (
                            <button className="btn btn-danger" onClick={deleteTask} disabled={!canDelete}
                                title={canDelete ? "" : "Only Todo tasks can be deleted"}>
                                Delete
                            </button>
                        )}
                    </div>
                </div>

                <Alert type="success">{notice}</Alert>
                <Alert>{actionError}</Alert>

                <p style={{ whiteSpace: "pre-wrap" }}>
                    {task.description || <span className="muted">No description</span>}
                </p>

                <div className="row" style={{ marginBottom: "1rem" }}>
                    <div>
                        <div className="muted">Status</div>
                        {canEdit ? (
                            <select value={task.status} onChange={(e) => changeStatus(e.target.value)}>
                                {STATUS_OPTIONS.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
                            </select>
                        ) : (
                            <Badge value={task.status} />
                        )}
                    </div>
                    <div><div className="muted">Priority</div><Badge value={task.priority} /></div>
                    <div><div className="muted">Due date</div>{formatDate(task.due_date)}</div>
                </div>

                <div className="row">
                    <div><div className="muted">Assignee</div>{task.assigned_to ? task.assigned_to.name : "Unassigned"}</div>
                    <div><div className="muted">Created by</div>{creator ? creator.name : `User #${task.created_by_id}`}</div>
                </div>
                <p className="muted" style={{ marginBottom: 0 }}>
                    Created {formatDateTime(task.created_at)} · Updated {formatDateTime(task.updated_at)}
                </p>
            </div>

            {showEdit && (
                <Modal title="Edit task" onClose={() => setShowEdit(false)}>
                    <TaskForm initial={task} members={project.members} submitLabel="Save"
                        onSubmit={saveEdit} onCancel={() => setShowEdit(false)} />
                </Modal>
            )}
        </>
    );
}
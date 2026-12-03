import { useState } from "react";
import { getErrorMessage } from "../api/client";
import { PRIORITY_OPTIONS } from "../constants";
import Alert from "./Alert";
import FormField from "./FormField";

export default function TaskForm({ initial, members, submitLabel, onSubmit, onCancel }) {
    const [form, setForm] = useState({
        title: initial?.title ?? "",
        description: initial?.description ?? "",
        priority: initial?.priority ?? "medium",
        assigned_to_id: initial?.assigned_to_id ? String(initial.assigned_to_id) : "",
        due_date: initial?.due_date ?? "",
    });
    const [errors, setErrors] = useState({});
    const [serverError, setServerError] = useState("");
    const [submitting, setSubmitting] = useState(false);

    const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value });

    const handleSubmit = async (e) => {
        e.preventDefault();
        setServerError("");
        const v = {};
        if (!form.title.trim()) v.title = "Title is required";
        else if (form.title.trim().length > 200) v.title = "Title must be 200 characters or fewer";
        if (form.description.length > 5000) v.description = "Description must be 5000 characters or fewer";
        setErrors(v);
        if (Object.keys(v).length) return;

        // Empty inputs become null so the backend sees "no value", not an empty string
        const payload = {
            title: form.title.trim(),
            description: form.description.trim() || null,
            priority: form.priority,
            assigned_to_id: form.assigned_to_id ? Number(form.assigned_to_id) : null,
            due_date: form.due_date || null,
        };

        setSubmitting(true);
        try {
            await onSubmit(payload);
        } catch (err) {
            setServerError(getErrorMessage(err));
        } finally {
            setSubmitting(false);
        }
    };

    return (
        <form onSubmit={handleSubmit} noValidate>
            <Alert>{serverError}</Alert>
            <FormField label="Title" name="title" value={form.title} onChange={handleChange} error={errors.title} />
            <div className="form-group">
                <label>
                    <span>Description</span>
                    <textarea name="description" rows={3} value={form.description} onChange={handleChange} />
                </label>
                {errors.description && <span className="field-error">{errors.description}</span>}
            </div>
            <div className="row">
                <div className="form-group">
                    <label>
                        <span>Priority</span>
                        <select name="priority" value={form.priority} onChange={handleChange}>
                            {PRIORITY_OPTIONS.map((o) => (
                                <option key={o.value} value={o.value}>{o.label}</option>
                            ))}
                        </select>
                    </label>
                </div>
                <div className="form-group">
                    <label>
                        <span>Due date</span>
                        <input type="date" name="due_date" value={form.due_date} onChange={handleChange} />
                    </label>
                </div>
            </div>
            <div className="form-group">
                <label>
                    <span>Assignee</span>
                    <select name="assigned_to_id" value={form.assigned_to_id} onChange={handleChange}>
                        <option value="">Unassigned</option>
                        {members.map((m) => (
                            <option key={m.user_id} value={m.user_id}>{m.name} ({m.email})</option>
                        ))}
                    </select>
                </label>
            </div>
            <div className="row">
                <button type="button" className="btn btn-secondary" onClick={onCancel}>Cancel</button>
                <button className="btn btn-primary" disabled={submitting}>
                    {submitting ? "Saving..." : submitLabel}
                </button>
            </div>
        </form>
    );
}
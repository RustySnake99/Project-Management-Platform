import { useState } from "react";
import { getErrorMessage } from "../api/client";
import { PROJECT_STATUS_OPTIONS } from "../constants";
import Alert from "./Alert";
import FormField from "./FormField";

export default function ProjectForm({ initial, showStatus = false, submitLabel, onSubmit, onCancel }) {
    const [form, setForm] = useState({
        name: initial?.name ?? "",
        description: initial?.description ?? "",
        status: initial?.status ?? "active",
    });
    const [errors, setErrors] = useState({});
    const [serverError, setServerError] = useState("");
    const [submitting, setSubmitting] = useState(false);
    const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value });

    const handleSubmit = async (e) => {
        e.preventDefault();
        setServerError("");
        const v = {};
        if (!form.name.trim()) v.name = "Name is required";
        else if (form.name.trim().length > 150) v.name = "Name must be 150 characters or fewer";
        if (form.description.length > 2000) v.description = "Description must be 2000 characters or fewer";
        setErrors(v);
        if (Object.keys(v).length) return;

        const payload = { name: form.name.trim(), description: form.description.trim() || null };
        if (showStatus) payload.status = form.status;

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
            <FormField label="Name" name="name" value={form.name} onChange={handleChange} error={errors.name} />
            <div className="form-group">
                <label>
                    <span>Description</span>
                    <textarea name="description" rows={3} value={form.description} onChange={handleChange} />
                </label>
                {errors.description && <span className="field-error">{errors.description}</span>}
            </div>
            {showStatus && (
                <div className="form-group">
                    <label>
                        <span>Status</span>
                        <select name="status" value={form.status} onChange={handleChange}>
                            {PROJECT_STATUS_OPTIONS.map((o) => (
                                <option key={o.value} value={o.value}>{o.label}</option>
                            ))}
                        </select>
                    </label>
                </div>
            )}
            <div className="row">
                <button type="button" className="btn btn-secondary" onClick={onCancel}>Cancel</button>
                <button className="btn btn-primary" disabled={submitting}>{submitting ? "Saving..." : submitLabel}</button>
            </div>
        </form>
    );
}
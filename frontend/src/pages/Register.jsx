import { useState } from "react";
import { Link, Navigate } from "react-router-dom";
import { getErrorMessage } from "../api/client";
import { useAuth } from "../context/AuthContext";
import Alert from "../components/Alert";
import FormField from "../components/FormField";

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export default function Register() {
    const { user, register } = useAuth();
    const [form, setForm] = useState({ name: "", email: "", password: "", confirm: "" });
    const [errors, setErrors] = useState({});
    const [serverError, setServerError] = useState("");
    const [submitting, setSubmitting] = useState(false);

    if (user) return <Navigate to="/" replace />;

    const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value });

    // Mirrors the backend rules (name 1-100 chars, password 8-64 chars)
    const validate = () => {
        const v = {};
        if (!form.name.trim()) v.name = "Name cannot be empty!";
        else if (form.name.trim().length > 100) v.name = "Name must not exceed 100 characters";
        if (!EMAIL_RE.test(form.email.trim())) v.email = "Please enter a valid email address";
        if (form.password.length < 8) v.password = "Password must be at least 8 characters";
        else if (form.password.length > 64) v.password = "Password must not exceed 64 characters";
        if (form.confirm !== form.password) v.confirm = "Passwords do not match";
        return v;
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setServerError("");
        const v = validate();
        setErrors(v);
        if (Object.keys(v).length) return;

        setSubmitting(true);
        try {
            await register(form.name.trim(), form.email.trim(), form.password);
        } catch (err) {
            setServerError(getErrorMessage(err));
        } finally {
            setSubmitting(false);
        }
    };

    return (
        <div className="auth-page">
            <form className="card auth-card" onSubmit={handleSubmit} noValidate>
                <h1>Create your account</h1>
                <Alert>{serverError}</Alert>
                <FormField label="Name" name="name" autoComplete="name"
                    value={form.name} onChange={handleChange} error={errors.name} />
                <FormField label="Email" name="email" type="email" autoComplete="email"
                    value={form.email} onChange={handleChange} error={errors.email} />
                <FormField label="Password" name="password" type="password" autoComplete="new-password"
                    value={form.password} onChange={handleChange} error={errors.password} />
                <FormField label="Confirm password" name="confirm" type="password" autoComplete="new-password"
                    value={form.confirm} onChange={handleChange} error={errors.confirm} />
                <button className="btn btn-primary btn-block" disabled={submitting}>
                    {submitting ? "Creating account..." : "Register"}
                </button>
                <p className="muted center">
                    Already registered? <Link to="/login">Log in</Link>
                </p>
            </form>
        </div>
    );
}
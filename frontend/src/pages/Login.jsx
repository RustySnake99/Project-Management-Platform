import { useState } from "react";
import { Link, Navigate } from "react-router-dom";
import { getErrorMessage } from "../api/client";
import { useAuth } from "../context/AuthContext";
import Alert from "../components/Alert";
import FormField from "../components/FormField";

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export default function Login() {
    const { user, login } = useAuth();
    const [form, setForm] = useState({ email: "", password: "" });
    const [errors, setErrors] = useState({});
    const [serverError, setServerError] = useState("");
    const [submitting, setSubmitting] = useState(false);

    if (user) return <Navigate to="/" replace />;

    const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value });

    const validate = () => {
        const v = {};
        if (!EMAIL_RE.test(form.email.trim())) v.email = "Enter a valid email address";
        if (!form.password) v.password = "Password is required";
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
            await login(form.email.trim(), form.password);
        } catch (err) {
            setServerError(getErrorMessage(err));
        } finally {
            setSubmitting(false);
        }
    };

    return (
        <div className="auth-page">
            <form className="card auth-card" onSubmit={handleSubmit} noValidate>
                <h1>Welcome back</h1>
                <p className="muted">Log in to manage your projects.</p>
                <Alert>{serverError}</Alert>
                <FormField label="Email" name="email" type="email" autoComplete="email"
                    value={form.email} onChange={handleChange} error={errors.email} />
                <FormField label="Password" name="password" type="password" autoComplete="current-password"
                    value={form.password} onChange={handleChange} error={errors.password} />
                <button className="btn btn-primary btn-block" disabled={submitting}>
                    {submitting ? "Logging in..." : "Log in"}
                </button>
                <p className="muted center">
                    No account? <Link to="/register">Register</Link>
                </p>
            </form>
        </div>
    );
}
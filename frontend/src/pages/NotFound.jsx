import { Link } from "react-router-dom";
import EmptyState from "../components/EmptyState";

export default function NotFound() {
    return (
        <div className="container">
            <EmptyState title="Page not found" message="The requested page doesn't exist.">
                <Link to="/" className="btn btn-primary">Back to dashboard</Link>
            </EmptyState>
        </div>
    );
}
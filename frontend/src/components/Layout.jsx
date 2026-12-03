import {Link, NavLink, Outlet, useNavigate} from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Layout() {
    const {user, logout} = useAuth();
    const navigate = useNavigate();

    const handleLogout = async() => {
        await logout();
        navigate("/login");
    };

    return (
        <>
            <header className="navbar">
                <Link to="/" className="brand">Project Management Platform</Link>
                <nav>
                    <NavLink to="/" end>Dashboard</NavLink>
                    <NavLink to="/projects">Projects</NavLink>
                </nav>
                <div className="nav-user">
                    <div className="nav-user">
                        <span>{user.name}</span>
                        <Link to="/projects" className="btn btn-primary btn-sm">New project</Link>
                        <Link to="/" className="btn btn-primary btn-sm">Home</Link>
                        <button className="btn btn-secondary" onClick={handleLogout}>Logout</button>
                    </div>
                </div>
            </header>
            <main className="container">
                <Outlet />
            </main>
        </>
    )
}
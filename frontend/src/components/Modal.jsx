import { useEffect } from "react";

export default function Modal({ title, onClose, children }) {
    useEffect(() => {
        const onKey = (e) => e.key === "Escape" && onClose();
        window.addEventListener("keydown", onKey);
        return () => window.removeEventListener("keydown", onKey);
    }, [onClose]);

    return (
        <div className="modal-backdrop" onMouseDown={onClose}>
            <div className="card modal" role="dialog" aria-modal="true" onMouseDown={(e) => e.stopPropagation()}>
                <div className="page-header">
                    <h2 style={{ margin: 0 }}>{title}</h2>
                    <button className="btn btn-secondary btn-sm" onClick={onClose}>Close</button>
                </div>
                {children}
            </div>
        </div>
    );
}
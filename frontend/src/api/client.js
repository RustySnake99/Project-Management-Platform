import axios from "axios";

export const TOKEN_KEY = "pm_token";

const api = axios.create({baseURL: import.meta.env.VITE_API_URL || "http://localhost:8000/api/v1"});
api.interceptors.request.use((config) => {
    const token = localStorage.getItem(TOKEN_KEY);
    if (token) config.headers.Authorization = `Bearer ${token}`;
    return config;
});
api.interceptors.response.use((response) => response, (error) => {
    const url = error.config?.url || "";
    if (error.response?.status == 401 && !url.includes("/auth/login")) {
        localStorage.removeItem(TOKEN_KEY);
        if (window.location.pathname != "/login") window.location.assign("/login");
    }
    return Promise.reject(error);
});

export function getErrorMessage(error) {
    const err = error.response?.data?.error;
    if (err?.details?.length) return err.details.map((d) => `${d.field}: ${d.message}`).join(". ");
    if (err?.message) return err.message;
    if (error.code == "ERR_NETWORK") return "Cannot reach server... Check if the backend is running!";
    return "Something went wrong.... please try again.";
}

export default api;
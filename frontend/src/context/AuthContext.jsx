import { createContext, useCallback, useContext, useEffect, useState } from "react";
import api, {TOKEN_KEY} from "../api/client";

const AuthContext = createContext(null);

export function AuthProvider({children}) {
    const [user, setUser] = useState(null);
    const [loading, setLoading] = useState(!!localStorage.getItem(TOKEN_KEY));

    useEffect(() => {
        if (!localStorage.getItem(TOKEN_KEY)) return;
        api.get("/auth/self").then(response => setUser(response.data)).catch(() => localStorage.removeItem(TOKEN_KEY)).finally(() => setLoading(false));
    }, []);

    const login = useCallback(async (email, password) => {
        const {data} = await api.post("/auth/login", {email, password});
        localStorage.setItem(TOKEN_KEY, data.access_token);
        const self = await api.get("/auth/self");
        setUser(self.data);
    }, []);
    const register = useCallback(async (name, email, password) => {
        await api.post("/auth/register", {name, email, password});
        await login(email, password);
    }, [login]);
    const logout = useCallback(async () => {
        try {
            await api.post("/auth/logout");
        } catch {}
        localStorage.removeItem(TOKEN_KEY);
        setUser(null);
    }, []);

    return (
        <AuthContext.Provider value={{user, loading, login, register, logout}}>{children}</AuthContext.Provider>
    );
}

export const useAuth = () => useContext(AuthContext);
import axios from "axios";

export const BaseUrl = process.env.REACT_APP_BASE_URL;
export const SESSION_KEY = "session";

axios.defaults.timeout = 10000;

const apiRoot = () => String(BaseUrl || "").replace(/\/$/, "");

export const getStoredSession = () => {
    try {
        return localStorage.getItem(SESSION_KEY) || "";
    } catch {
        return "";
    }
};

export const setStoredSession = (token) => {
    try {
        localStorage.setItem(SESSION_KEY, token);
    } catch {
        /* ignore quota / private mode */
    }
};

export const clearStoredSession = () => {
    try {
        localStorage.removeItem(SESSION_KEY);
    } catch {
        /* ignore */
    }
};

export const authHeaders = (token) => ({
    Authorization: `Bearer ${token}`,
});

export const photoUrl = (folder, path) => {
    if (!path) return null;
    return `${apiRoot()}/static/${folder}/${String(path).replace(/^\//, "")}`;
};

const withAuth = (token) => ({ headers: authHeaders(token) });

export const checkAuth = (token) =>
    axios.get(`${apiRoot()}/user/api/v1/check-auth`, withAuth(token));

export const signIn = (data) =>
    axios.post(`${apiRoot()}/user/api/v1/sign-in`, {
        login: data.login,
        password: data.password,
    });

export const signUp = (data) =>
    axios.post(`${apiRoot()}/user/api/v1/sign-up`, {
        login: data.login,
        password: data.password,
        confirm: data.confirm,
    });

export const logout = (token) =>
    axios.post(`${apiRoot()}/user/api/v1/logout`, {}, withAuth(token));

export const getFlats = (token) =>
    axios.get(`${apiRoot()}/flat/api/v1/all`, withAuth(token));

export const addFlat = (formData, token) =>
    axios.post(`${apiRoot()}/flat/api/v1/add`, formData, withAuth(token));

export const getFlatDetails = (flatId, token) =>
    axios.get(`${apiRoot()}/flat/api/v1/${flatId}`, withAuth(token));

export const getReports = (token) =>
    axios.get(`${apiRoot()}/report/api/v1/all`, withAuth(token));

export const addReport = (formData, token) =>
    axios.post(`${apiRoot()}/report/api/v1/add`, formData, withAuth(token));

export const getReportDetails = (reportId, token) =>
    axios.get(`${apiRoot()}/report/api/v1/${reportId}`, withAuth(token));

export const watchReportProgress = async (reportId, token, { signal, onProgress } = {}) => {
    const resp = await fetch(`${apiRoot()}/report/api/v1/task/${reportId}`, {
        method: "GET",
        headers: {
            ...authHeaders(token),
            Accept: "text/event-stream",
        },
        signal,
    });

    if (!resp.ok || !resp.body) return;

    const reader = resp.body.getReader();
    const decoder = new TextDecoder("utf-8");

    let buffer = "";
    let gotEnd = false;

    while (true) {
        const { value, done } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });

        let nlIndex;
        while ((nlIndex = buffer.indexOf("\n")) !== -1) {
            const line = buffer.slice(0, nlIndex).trim();
            buffer = buffer.slice(nlIndex + 1);

            if (!line) continue;

            if (line.toLowerCase() === "end") {
                gotEnd = true;
                break;
            }

            const num = Number(line);
            if (!Number.isNaN(num) && typeof onProgress === "function") {
                onProgress(Math.max(0, Math.min(100, num)));
            }
        }

        if (gotEnd) break;
        if (buffer.length > 2000) buffer = buffer.slice(-2000);
    }
};

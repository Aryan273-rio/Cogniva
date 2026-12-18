import axios from "axios";

const api = axios.create({
  // Set VITE_API_URL in frontend/.env.production when you deploy
  baseURL: import.meta.env.VITE_API_URL || "http://127.0.0.1:8000",
  // AI calls can take a while; avoid failing too early
  timeout: 120000,
});

// Attach the JWT to every request
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Expired or invalid token: clear it and send the user to login
api.interceptors.response.use(
  (response) => response,
  (error) => {
    const onAuthPage = window.location.pathname.startsWith("/login");
    if (error.response?.status === 401 && !onAuthPage) {
      localStorage.removeItem("token");
      window.location.href = "/login";
    }
    return Promise.reject(error);
  }
);

export default api;

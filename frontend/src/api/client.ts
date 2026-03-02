import axios from "axios";

const api = axios.create({
  baseURL: "/api",
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// При 401 на защищённых запросах — очистить токен, редирект на /login.
// Запрос логина (/login) обрабатывает 401 самостоятельно — не перехватываем.
api.interceptors.response.use(
  (response) => response,
  (error) => {
    const isLoginRequest = error.config?.url?.includes("/login");
    if (error.response?.status === 401 && !isLoginRequest) {
      localStorage.removeItem("token");
      // Не используем useNavigate — интерцептор вне React-контекста
      window.location.href = "/login";
    }
    return Promise.reject(error);
  }
);

export async function getFilterOptions() {
  const { data } = await api.get("/cars/filter-options");
  return data;
}

export default api;

import { useState } from "react";
import { useNavigate, Navigate } from "react-router-dom";
import { Form, Input, Button, Card, App } from "antd";
import axios from "axios";
import api from "../api/client";
import { setToken, isAuthenticated } from "../utils/auth";

interface LoginForm {
  username: string;
  password: string;
}

export default function LoginPage() {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const { message } = App.useApp();

  // Если уже авторизован — на главную
  if (isAuthenticated()) {
    return <Navigate to="/" replace />;
  }

  const handleLogin = async (values: LoginForm) => {
    setLoading(true);
    try {
      const { data } = await api.post("/login", values);
      setToken(data.access_token);
      navigate("/", { replace: true });
    } catch (err: unknown) {
      if (axios.isAxiosError(err) && err.response?.status === 401) {
        message.error("Неверный логин или пароль");
      } else {
        message.error("Сервер недоступен");
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-wrapper">
      <Card title="Вход в систему" style={{ width: 400 }}>
        <Form<LoginForm> onFinish={handleLogin} layout="vertical">
          <Form.Item
            name="username"
            label="Логин"
            rules={[{ required: true, message: "Введите логин" }]}
          >
            <Input autoFocus />
          </Form.Item>
          <Form.Item
            name="password"
            label="Пароль"
            rules={[{ required: true, message: "Введите пароль" }]}
          >
            <Input.Password />
          </Form.Item>
          <Form.Item>
            <Button type="primary" htmlType="submit" loading={loading} block>
              Войти
            </Button>
          </Form.Item>
        </Form>
      </Card>
    </div>
  );
}

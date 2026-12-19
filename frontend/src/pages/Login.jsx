import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import api from "../services/api";
import Toast, { getErrorText, makeNotice } from "../components/Toast";
import "./pages.css";

function Login() {
  const navigate = useNavigate();

  const [formData, setFormData] = useState({
    email: "",
    password: "",
  });

  const [notice, setNotice] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleChange = (event) => {
    setFormData({
      ...formData,
      [event.target.name]: event.target.value,
    });
  };

  const handleSubmit = async (event) => {
    event.preventDefault();

    setLoading(true);
    setNotice(null);

    try {
      const response = await api.post("/auth/login", formData);

      localStorage.setItem("token", response.data.access_token);

      navigate("/dashboard");
    } catch (error) {
      setNotice(makeNotice("error", getErrorText(error, "Login failed")));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-layout">
      <Toast notice={notice} onClose={() => setNotice(null)} />

      <div className="form-container">
        <h1>Login</h1>

        <form onSubmit={handleSubmit}>
          <input
            type="email"
            name="email"
            placeholder="Enter your email"
            value={formData.email}
            onChange={handleChange}
            required
          />

          <input
            type="password"
            name="password"
            placeholder="Enter your password"
            value={formData.password}
            onChange={handleChange}
            required
          />

          <button type="submit" disabled={loading}>
            {loading ? "Logging in..." : "Login"}
          </button>
        </form>

        <p>
          Don't have an account? <Link to="/register">Register</Link>
        </p>
      </div>

      <aside className="auth-aside">
        <h2>Pick up where you left off.</h2>
        <ul>
          <li>
            <strong>Your documents</strong>
            <span>Every PDF you uploaded, with its summary and quizzes.</span>
          </li>
          <li>
            <strong>Your scores</strong>
            <span>Quiz results and averages on the Analytics page.</span>
          </li>
          <li>
            <strong>Your saved cards</strong>
            <span>The flashcards you saved to review again.</span>
          </li>
        </ul>
      </aside>
    </div>
  );
}

export default Login;
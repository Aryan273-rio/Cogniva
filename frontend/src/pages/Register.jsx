import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import api from "../services/api";
import Toast, { getErrorText, makeNotice } from "../components/Toast";
import "./pages.css";

function Register() {
  const navigate = useNavigate();

  const [formData, setFormData] = useState({
    name: "",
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
      const response = await api.post("/auth/register", formData);

      setNotice(makeNotice("success", response.data.message));

      setTimeout(() => {
        navigate("/login");
      }, 1000);
    } catch (error) {
      setNotice(makeNotice("error", getErrorText(error, "Registration failed")));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-layout">
      <Toast notice={notice} onClose={() => setNotice(null)} />

      <div className="form-container">
        <h1>Create Account</h1>

        <form onSubmit={handleSubmit}>
          <input
            type="text"
            name="name"
            placeholder="Enter your name"
            value={formData.name}
            onChange={handleChange}
            required
          />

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
            placeholder="Enter your password (at least 8 characters)"
            value={formData.password}
            onChange={handleChange}
            minLength={8}
            required
          />

          <button type="submit" disabled={loading}>
            {loading ? "Registering..." : "Register"}
          </button>
        </form>

        <p>
          Already have an account? <Link to="/login">Login</Link>
        </p>
      </div>

      <aside className="auth-aside">
        <h2>Start with one PDF.</h2>
        <ul>
          <li>
            <strong>Upload your notes</strong>
            <span>Text-based PDFs up to 10 MB and 300 pages.</span>
          </li>
          <li>
            <strong>Generate study material</strong>
            <span>Summaries, quizzes, flashcards and a tutor for your document.</span>
          </li>
          <li>
            <strong>Track your progress</strong>
            <span>Scores and history stay on your account.</span>
          </li>
        </ul>
      </aside>
    </div>
  );
}

export default Register;
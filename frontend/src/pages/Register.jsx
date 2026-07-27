import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext.jsx";

export default function Register() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({ name: "", email: "", password: "", target_role: "" });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const update = (field) => (e) => setForm({ ...form, [field]: e.target.value });

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await register(form);
      navigate("/");
    } catch (err) {
      setError(err.response?.data?.detail || "Registration failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-ink px-4">
      <div className="bg-white rounded-2xl shadow-lg w-full max-w-sm p-8">
        <div className="tag border-indigo text-indigo mb-3">Get started</div>
        <h1 className="text-2xl font-bold mb-1">Create your account</h1>
        <p className="text-sm text-slate mb-6">Set up your placement prep workspace.</p>

        <form onSubmit={handleSubmit} className="space-y-3">
          <input required placeholder="Full name" value={form.name} onChange={update("name")} className="input" />
          <input type="email" required placeholder="Email" value={form.email} onChange={update("email")} className="input" />
          <input type="password" required placeholder="Password" value={form.password} onChange={update("password")} className="input" />
          <input
            placeholder="Target role (e.g. Backend Developer)"
            value={form.target_role}
            onChange={update("target_role")}
            className="input"
          />

          {error && <p className="text-sm text-danger">{error}</p>}

          <button type="submit" disabled={loading} className="btn-secondary w-full">
            {loading ? "Creating account..." : "Create account"}
          </button>
        </form>

        <p className="text-sm text-slate mt-5">
          Already registered?{" "}
          <Link to="/login" className="text-indigo font-medium">
            Sign in
          </Link>
        </p>
      </div>
    </div>
  );
}

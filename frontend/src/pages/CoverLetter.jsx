import { useEffect, useState } from "react";
import client from "../api/client";

export default function CoverLetter() {
  const [resumes, setResumes] = useState([]);
  const [form, setForm] = useState({ resume_id: "", company: "", role: "", job_description: "", tone: "professional" });
  const [letter, setLetter] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    client.get("/resume").then(({ data }) => {
      setResumes(data);
      if (data.length > 0) setForm((f) => ({ ...f, resume_id: data[0].id }));
    });
  }, []);

  const update = (field) => (e) => setForm({ ...form, [field]: e.target.value });

  const submit = async () => {
    if (!form.resume_id || !form.company.trim() || !form.role.trim()) {
      setError("Resume, company, and role are required.");
      return;
    }
    setLoading(true);
    setError("");
    try {
      const { data } = await client.post("/cover-letter/generate", form);
      setLetter(data.content);
    } catch (err) {
      setError(err.response?.data?.detail || "Generation failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h1 className="text-2xl font-bold mb-1">Cover Letter Generator</h1>
      <p className="text-slate mb-6">Generates a tailored cover letter from your resume and the role details.</p>

      <div className="card space-y-3">
        <select value={form.resume_id} onChange={update("resume_id")} className="input">
          {resumes.map((r) => (
            <option key={r.id} value={r.id}>{r.filename}</option>
          ))}
        </select>
        <div className="grid sm:grid-cols-2 gap-3">
          <input placeholder="Company" value={form.company} onChange={update("company")} className="input" />
          <input placeholder="Role" value={form.role} onChange={update("role")} className="input" />
        </div>
        <textarea
          placeholder="Job description (optional, improves relevance)"
          value={form.job_description}
          onChange={update("job_description")}
          rows={4}
          className="input"
        />
        <select value={form.tone} onChange={update("tone")} className="input">
          <option value="professional">Professional</option>
          <option value="enthusiastic">Enthusiastic</option>
          <option value="concise">Concise</option>
        </select>
        <button onClick={submit} disabled={loading} className="btn-primary">
          {loading ? "Writing..." : "Generate cover letter"}
        </button>
        {error && <p className="text-danger text-sm">{error}</p>}
      </div>

      {letter && <div className="card mt-4 whitespace-pre-wrap text-sm leading-relaxed">{letter}</div>}
    </div>
  );
}

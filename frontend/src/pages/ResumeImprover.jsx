import { useEffect, useState } from "react";
import client from "../api/client";

export default function ResumeImprover() {
  const [resumes, setResumes] = useState([]);
  const [resumeId, setResumeId] = useState("");
  const [targetRole, setTargetRole] = useState("");
  const [suggestions, setSuggestions] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    client.get("/resume").then(({ data }) => {
      setResumes(data);
      if (data.length > 0) setResumeId(data[0].id);
    });
  }, []);

  const submit = async () => {
    if (!resumeId) {
      setError("Upload a resume first (see ATS Resume Analyzer).");
      return;
    }
    setLoading(true);
    setError("");
    setSuggestions("");
    try {
      const { data } = await client.post("/resume/improve", { resume_id: resumeId, target_role: targetRole });
      setSuggestions(data.suggestions);
    } catch (err) {
      setError(err.response?.data?.detail || "Request failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h1 className="text-2xl font-bold mb-1">AI Resume Improver</h1>
      <p className="text-slate mb-6">Get specific, rewritten suggestions for your weakest resume sections.</p>

      <div className="card space-y-3">
        <div>
          <label className="text-sm font-medium block mb-1">Resume</label>
          <select value={resumeId} onChange={(e) => setResumeId(e.target.value)} className="input">
            {resumes.map((r) => (
              <option key={r.id} value={r.id}>{r.filename}</option>
            ))}
          </select>
        </div>
        <div>
          <label className="text-sm font-medium block mb-1">Target role (optional)</label>
          <input
            value={targetRole}
            onChange={(e) => setTargetRole(e.target.value)}
            placeholder="e.g. Frontend Developer"
            className="input"
          />
        </div>
        <button onClick={submit} disabled={loading} className="btn-primary">
          {loading ? "Analyzing..." : "Get improvement suggestions"}
        </button>
        {error && <p className="text-danger text-sm">{error}</p>}
      </div>

      {suggestions && <div className="card mt-4 whitespace-pre-wrap text-sm leading-relaxed">{suggestions}</div>}
    </div>
  );
}

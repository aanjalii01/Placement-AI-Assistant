import { useEffect, useState } from "react";
import client from "../api/client";
import ScoreBadge from "../components/ScoreBadge.jsx";

export default function JDMatcher() {
  const [resumes, setResumes] = useState([]);
  const [resumeId, setResumeId] = useState("");
  const [jobTitle, setJobTitle] = useState("");
  const [jobDescription, setJobDescription] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    client.get("/resume").then(({ data }) => {
      setResumes(data);
      if (data.length > 0) setResumeId(data[0].id);
    });
  }, []);

  const submit = async () => {
    if (!resumeId || !jobDescription.trim()) {
      setError("Upload a resume and paste a job description first.");
      return;
    }
    setLoading(true);
    setError("");
    try {
      const { data } = await client.post("/match", {
        resume_id: resumeId, job_title: jobTitle, job_description: jobDescription,
      });
      setResult(data);
    } catch (err) {
      setError(err.response?.data?.detail || "Matching failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h1 className="text-2xl font-bold mb-1">Job Description Matcher</h1>
      <p className="text-slate mb-6">
        Compares your resume against a job description using Gemini embeddings + FAISS similarity search.
      </p>

      <div className="card space-y-3">
        <select value={resumeId} onChange={(e) => setResumeId(e.target.value)} className="input">
          {resumes.map((r) => (
            <option key={r.id} value={r.id}>{r.filename}</option>
          ))}
        </select>
        <input
          value={jobTitle}
          onChange={(e) => setJobTitle(e.target.value)}
          placeholder="Job title (optional)"
          className="input"
        />
        <textarea
          value={jobDescription}
          onChange={(e) => setJobDescription(e.target.value)}
          placeholder="Paste the full job description here..."
          rows={6}
          className="input"
        />
        <button onClick={submit} disabled={loading} className="btn-primary">
          {loading ? "Matching..." : "Compute match"}
        </button>
        {error && <p className="text-danger text-sm">{error}</p>}
      </div>

      {result && (
        <div className="card mt-4 flex flex-col sm:flex-row gap-6">
          <ScoreBadge score={result.match_score} max={100} size={100} label="Match Score" />
          <div className="flex-1 grid sm:grid-cols-2 gap-4">
            <div>
              <h4 className="font-semibold text-sm mb-2 text-emerald-dark">Matching skills</h4>
              <div className="flex flex-wrap gap-1.5">
                {result.matching_skills.map((s, i) => <span key={i} className="tag border-emerald text-emerald-dark">{s}</span>)}
              </div>
            </div>
            <div>
              <h4 className="font-semibold text-sm mb-2 text-danger">Missing skills</h4>
              <div className="flex flex-wrap gap-1.5">
                {result.missing_skills.map((s, i) => <span key={i} className="tag border-danger text-danger">{s}</span>)}
              </div>
            </div>
            <div className="sm:col-span-2">
              <h4 className="font-semibold text-sm mb-2">Suggestions</h4>
              <p className="text-sm text-slate">{result.suggestions}</p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

import { useEffect, useState } from "react";
import client from "../api/client";
import ScoreBadge from "../components/ScoreBadge.jsx";

export default function ResumeAnalyzer() {
  const [resumes, setResumes] = useState([]);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");
  const [selected, setSelected] = useState(null);

  const load = async () => {
    const { data } = await client.get("/resume");
    setResumes(data);
    if (data.length > 0) setSelected(data[0]);
  };

  useEffect(() => {
    load();
  }, []);

  const handleUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    const formData = new FormData();
    formData.append("file", file);
    setUploading(true);
    setError("");
    try {
      const { data } = await client.post("/resume/upload", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      await load();
      setSelected(data);
    } catch (err) {
      setError(err.response?.data?.detail || "Upload failed.");
    } finally {
      setUploading(false);
    }
  };

  return (
    <div>
      <h1 className="text-2xl font-bold mb-1">ATS Resume Analyzer</h1>
      <p className="text-slate mb-6">Upload a PDF or TXT resume to get an ATS compatibility score.</p>

      <label className="btn-secondary inline-block cursor-pointer mb-6">
        {uploading ? "Analyzing..." : "Upload resume"}
        <input type="file" accept=".pdf,.txt" className="hidden" onChange={handleUpload} disabled={uploading} />
      </label>
      {error && <p className="text-danger text-sm mb-4">{error}</p>}

      {resumes.length > 0 && (
        <div className="flex gap-2 mb-6 flex-wrap">
          {resumes.map((r) => (
            <button
              key={r.id}
              onClick={() => setSelected(r)}
              className={`text-sm px-3 py-1.5 rounded-lg border ${
                selected?.id === r.id ? "border-emerald bg-emerald/10 text-emerald-dark" : "border-mist text-slate"
              }`}
            >
              {r.filename}
            </button>
          ))}
        </div>
      )}

      {selected && (
        <div className="card flex flex-col sm:flex-row gap-6">
          <ScoreBadge score={selected.ats_score || 0} max={100} size={100} label="ATS Score" />
          <div className="flex-1 grid sm:grid-cols-2 gap-4">
            <div>
              <h4 className="font-semibold text-sm mb-2 text-emerald-dark">Strengths</h4>
              <ul className="text-sm space-y-1 list-disc list-inside text-slate">
                {(selected.ats_report?.strengths || []).map((s, i) => <li key={i}>{s}</li>)}
              </ul>
            </div>
            <div>
              <h4 className="font-semibold text-sm mb-2 text-danger">Issues to fix</h4>
              <ul className="text-sm space-y-1 list-disc list-inside text-slate">
                {(selected.ats_report?.issues || []).map((s, i) => <li key={i}>{s}</li>)}
              </ul>
            </div>
            <div className="sm:col-span-2">
              <h4 className="font-semibold text-sm mb-2 text-indigo">Keywords detected</h4>
              <div className="flex flex-wrap gap-1.5">
                {(selected.ats_report?.keywords_found || []).map((k, i) => (
                  <span key={i} className="tag border-indigo text-indigo">{k}</span>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}

      {resumes.length === 0 && !uploading && (
        <p className="text-sm text-slate">No resumes uploaded yet.</p>
      )}
    </div>
  );
}

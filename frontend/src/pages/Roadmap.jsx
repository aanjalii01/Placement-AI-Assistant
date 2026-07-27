import { useState } from "react";
import client from "../api/client";

export default function Roadmap() {
  const [targetRole, setTargetRole] = useState("");
  const [skillsText, setSkillsText] = useState("");
  const [weeks, setWeeks] = useState(8);
  const [content, setContent] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const submit = async () => {
    if (!targetRole.trim()) {
      setError("Enter a target role first.");
      return;
    }
    setLoading(true);
    setError("");
    try {
      const current_skills = skillsText.split(",").map((s) => s.trim()).filter(Boolean);
      const { data } = await client.post("/roadmap/generate", {
        target_role: targetRole, current_skills, timeframe_weeks: weeks,
      });
      setContent(data.content);
    } catch (err) {
      setError(err.response?.data?.detail || "Generation failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h1 className="text-2xl font-bold mb-1">Personalized Learning Roadmap</h1>
      <p className="text-slate mb-6">A week-by-week plan to build the skills your target role needs.</p>

      <div className="card space-y-3">
        <input
          value={targetRole}
          onChange={(e) => setTargetRole(e.target.value)}
          placeholder="Target role, e.g. Data Analyst"
          className="input"
        />
        <input
          value={skillsText}
          onChange={(e) => setSkillsText(e.target.value)}
          placeholder="Current skills, comma separated (optional)"
          className="input"
        />
        <div>
          <label className="text-sm font-medium block mb-1">Timeframe: {weeks} weeks</label>
          <input
            type="range"
            min="2"
            max="24"
            value={weeks}
            onChange={(e) => setWeeks(parseInt(e.target.value, 10))}
            className="w-full"
          />
        </div>
        <button onClick={submit} disabled={loading} className="btn-primary">
          {loading ? "Building plan..." : "Generate roadmap"}
        </button>
        {error && <p className="text-danger text-sm">{error}</p>}
      </div>

      {content && <div className="card mt-4 whitespace-pre-wrap text-sm leading-relaxed">{content}</div>}
    </div>
  );
}

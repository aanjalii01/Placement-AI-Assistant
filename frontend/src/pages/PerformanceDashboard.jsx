import { useEffect, useState } from "react";
import client from "../api/client";
import ScoreBadge from "../components/ScoreBadge.jsx";

export default function PerformanceDashboard() {
  const [summary, setSummary] = useState(null);

  useEffect(() => {
    client.get("/dashboard/summary").then(({ data }) => setSummary(data));
  }, []);

  if (!summary) return <p className="text-slate">Loading...</p>;

  return (
    <div>
      <h1 className="text-2xl font-bold mb-1">Interview Performance Dashboard</h1>
      <p className="text-slate mb-6">Your mock interview history and score trends at a glance.</p>

      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mb-8">
        <div className="card text-center">
          <p className="text-2xl font-bold font-mono">{summary.total_sessions}</p>
          <p className="text-xs text-slate mt-1">Total sessions</p>
        </div>
        <div className="card text-center">
          <p className="text-2xl font-bold font-mono">{summary.hr_sessions}</p>
          <p className="text-xs text-slate mt-1">HR interviews</p>
        </div>
        <div className="card text-center">
          <p className="text-2xl font-bold font-mono">{summary.technical_sessions}</p>
          <p className="text-xs text-slate mt-1">Technical interviews</p>
        </div>
        <div className="card flex flex-col items-center">
          <ScoreBadge score={summary.average_score} max={10} size={56} />
          <p className="text-xs text-slate mt-1">Average score</p>
        </div>
      </div>

      <h3 className="font-semibold mb-3">Recent sessions</h3>
      <div className="space-y-3">
        {summary.recent_sessions.map((s) => (
          <div key={s.id} className="card flex items-center justify-between">
            <div>
              <p className="font-medium capitalize">{s.interview_type} interview — {s.role}</p>
              <p className="text-xs text-slate font-mono">{new Date(s.created_at).toLocaleString()}</p>
            </div>
            <ScoreBadge score={s.overall_score || 0} max={10} size={48} />
          </div>
        ))}
        {summary.recent_sessions.length === 0 && (
          <p className="text-sm text-slate">No completed interviews yet — try a Mock HR or Technical Interview.</p>
        )}
      </div>
    </div>
  );
}

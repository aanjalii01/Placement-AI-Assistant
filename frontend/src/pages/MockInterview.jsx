import { useState } from "react";
import { useParams } from "react-router-dom";
import client from "../api/client";
import ScoreBadge from "../components/ScoreBadge.jsx";

const META = {
  hr: { title: "Mock HR Interview", desc: "Behavioral questions with instant feedback on each answer." },
  technical: { title: "Mock Technical Interview", desc: "Technical questions scored turn by turn." },
};

export default function MockInterview() {
  const { type } = useParams(); // "hr" | "technical"
  const meta = META[type] || META.hr;

  const [role, setRole] = useState("");
  const [session, setSession] = useState(null);
  const [answer, setAnswer] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const start = async () => {
    if (!role.trim()) {
      setError("Enter the role you're interviewing for.");
      return;
    }
    setLoading(true);
    setError("");
    try {
      const { data } = await client.post("/interview/start", { interview_type: type, role, max_turns: 5 });
      setSession(data);
    } catch (err) {
      setError(err.response?.data?.detail || "Could not start interview.");
    } finally {
      setLoading(false);
    }
  };

  const submitAnswer = async () => {
    if (!answer.trim()) return;
    setLoading(true);
    setError("");
    try {
      const { data } = await client.post(`/interview/${session.id}/answer`, { answer });
      setSession(data);
      setAnswer("");
    } catch (err) {
      setError(err.response?.data?.detail || "Could not submit answer.");
    } finally {
      setLoading(false);
    }
  };

  const currentTurn = session?.turns?.[session.turns.length - 1];
  const awaitingAnswer = currentTurn && currentTurn.answer == null;

  return (
    <div>
      <h1 className="text-2xl font-bold mb-1">{meta.title}</h1>
      <p className="text-slate mb-6">{meta.desc}</p>

      {!session && (
        <div className="card space-y-3 max-w-md">
          <input
            value={role}
            onChange={(e) => setRole(e.target.value)}
            placeholder="Role you're interviewing for, e.g. Product Manager"
            className="input"
          />
          <button onClick={start} disabled={loading} className="btn-primary">
            {loading ? "Starting..." : "Start interview"}
          </button>
          {error && <p className="text-danger text-sm">{error}</p>}
        </div>
      )}

      {session && (
        <div className="space-y-4">
          {session.turns.map((t, i) => (
            <div key={i} className="card">
              <p className="font-medium mb-2">Q{i + 1}: {t.question}</p>
              {t.answer && <p className="text-sm text-slate mb-2">You answered: {t.answer}</p>}
              {t.feedback && (
                <div className="flex items-start gap-3 mt-2 border-t border-mist pt-2">
                  <ScoreBadge score={t.score || 0} max={10} size={48} />
                  <p className="text-sm text-slate">{t.feedback}</p>
                </div>
              )}
            </div>
          ))}

          {awaitingAnswer && (
            <div className="card space-y-3">
              <textarea
                value={answer}
                onChange={(e) => setAnswer(e.target.value)}
                placeholder="Type your answer..."
                rows={4}
                className="input"
              />
              <button onClick={submitAnswer} disabled={loading} className="btn-primary">
                {loading ? "Evaluating..." : "Submit answer"}
              </button>
              {error && <p className="text-danger text-sm">{error}</p>}
            </div>
          )}

          {session.status === "completed" && (
            <div className="card border-emerald">
              <div className="flex items-center gap-4">
                <ScoreBadge score={session.overall_score || 0} max={10} size={80} label="Overall" />
                <div>
                  <h3 className="font-semibold mb-1">Interview complete</h3>
                  <p className="text-sm text-slate">{session.overall_feedback}</p>
                </div>
              </div>
              <button
                onClick={() => { setSession(null); setRole(""); }}
                className="btn-secondary mt-4"
              >
                Start another interview
              </button>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

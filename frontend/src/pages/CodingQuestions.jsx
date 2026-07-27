import { useState } from "react";
import client from "../api/client";

export default function CodingQuestions() {
  const [topic, setTopic] = useState("Arrays & Strings");
  const [difficulty, setDifficulty] = useState("medium");
  const [count, setCount] = useState(5);
  const [questions, setQuestions] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [revealed, setRevealed] = useState({});

  const submit = async () => {
    setLoading(true);
    setError("");
    setRevealed({});
    try {
      const { data } = await client.post("/coding-questions/generate", { topic, difficulty, count });
      setQuestions(data.questions);
    } catch (err) {
      setError(err.response?.data?.detail || "Generation failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h1 className="text-2xl font-bold mb-1">Coding Question Generator</h1>
      <p className="text-slate mb-6">Generate practice problems by topic and difficulty, with hints on demand.</p>

      <div className="card space-y-3">
        <input value={topic} onChange={(e) => setTopic(e.target.value)} placeholder="Topic" className="input" />
        <div className="grid grid-cols-2 gap-3">
          <select value={difficulty} onChange={(e) => setDifficulty(e.target.value)} className="input">
            <option value="easy">Easy</option>
            <option value="medium">Medium</option>
            <option value="hard">Hard</option>
          </select>
          <input
            type="number"
            min="1"
            max="10"
            value={count}
            onChange={(e) => setCount(parseInt(e.target.value, 10))}
            className="input"
          />
        </div>
        <button onClick={submit} disabled={loading} className="btn-primary">
          {loading ? "Generating..." : "Generate questions"}
        </button>
        {error && <p className="text-danger text-sm">{error}</p>}
      </div>

      <div className="mt-4 space-y-3">
        {questions.map((q, i) => (
          <div key={i} className="card">
            <div className="flex justify-between items-start">
              <p className="font-medium">{i + 1}. {q.question}</p>
              <span className="tag border-mist text-slate">{q.difficulty}</span>
            </div>
            <button
              onClick={() => setRevealed((r) => ({ ...r, [i]: !r[i] }))}
              className="text-xs text-indigo mt-2 font-mono"
            >
              {revealed[i] ? "Hide hint" : "Show hint"}
            </button>
            {revealed[i] && <p className="text-sm text-slate mt-1">{q.hint}</p>}
          </div>
        ))}
      </div>
    </div>
  );
}

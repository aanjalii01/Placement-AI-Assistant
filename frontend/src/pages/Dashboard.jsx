import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext.jsx";

const MODULES = [
  { to: "/resume", title: "ATS Resume Analyzer", desc: "Upload your resume and get an ATS score with strengths and issues.", tag: "AI" },
  { to: "/resume/improve", title: "AI Resume Improver", desc: "Get rewritten bullet points and structural suggestions.", tag: "AI" },
  { to: "/match", title: "Job Description Matcher", desc: "See how well your resume matches a JD using embeddings + FAISS.", tag: "RAG" },
  { to: "/cover-letter", title: "Cover Letter Generator", desc: "Generate a tailored cover letter from your resume and a JD.", tag: "AI" },
  { to: "/interview/hr", title: "Mock HR Interview", desc: "Practice behavioral questions with instant AI feedback.", tag: "AI" },
  { to: "/interview/technical", title: "Mock Technical Interview", desc: "Practice technical questions scored turn by turn.", tag: "AI" },
  { to: "/coding-questions", title: "Coding Question Generator", desc: "Generate practice coding questions by topic and difficulty.", tag: "AI" },
  { to: "/roadmap", title: "Learning Roadmap", desc: "A personalized, week-by-week plan toward your target role.", tag: "AI" },
  { to: "/performance", title: "Performance Dashboard", desc: "Track your mock interview scores over time.", tag: "Data" },
];

export default function Dashboard() {
  const { user } = useAuth();

  return (
    <div>
      <div className="mb-8">
        <div className="tag border-emerald text-emerald-dark mb-2">Welcome back</div>
        <h1 className="text-3xl font-bold">Hi {user?.name?.split(" ")[0] || "there"} 👋</h1>
        <p className="text-slate mt-1">
          {user?.target_role ? `Preparing for: ${user.target_role}` : "Pick a module to get started."}
        </p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {MODULES.map((m) => (
          <Link key={m.to} to={m.to} className="card hover:shadow-md hover:-translate-y-0.5 transition-transform">
            <div className="flex items-center justify-between mb-2">
              <h3 className="font-semibold text-ink">{m.title}</h3>
              <span className="tag border-mist text-slate">{m.tag}</span>
            </div>
            <p className="text-sm text-slate">{m.desc}</p>
          </Link>
        ))}
      </div>
    </div>
  );
}

import { NavLink } from "react-router-dom";
import { useAuth } from "../context/AuthContext.jsx";

const NAV_SECTIONS = [
  { label: "Overview", links: [{ to: "/", label: "Dashboard" }] },
  {
    label: "Resume",
    links: [
      { to: "/resume", label: "ATS Resume Analyzer" },
      { to: "/resume/improve", label: "AI Resume Improver" },
      { to: "/match", label: "Job Description Matcher" },
      { to: "/cover-letter", label: "Cover Letter Generator" },
    ],
  },
  {
    label: "Interview Prep",
    links: [
      { to: "/interview/hr", label: "Mock HR Interview" },
      { to: "/interview/technical", label: "Mock Technical Interview" },
      { to: "/coding-questions", label: "Coding Question Generator" },
      { to: "/performance", label: "Performance Dashboard" },
    ],
  },
  {
    label: "Growth",
    links: [{ to: "/roadmap", label: "Learning Roadmap" }],
  },
];

export default function Sidebar() {
  const { user, logout } = useAuth();

  return (
    <aside className="w-64 bg-ink text-white min-h-screen flex flex-col shrink-0">
      <div className="p-5 border-b border-white/10">
        <div className="tag border-emerald text-emerald">Career Prep</div>
        <h1 className="font-display font-bold text-lg mt-2 leading-tight">
          Placement &amp;
          <br />
          Interview Prep AI
        </h1>
        {user && <p className="text-xs text-mist mt-2 font-mono truncate">{user.email}</p>}
      </div>

      <nav className="flex-1 overflow-y-auto py-3">
        {NAV_SECTIONS.map((section) => (
          <div key={section.label} className="mb-4">
            <p className="px-5 text-[11px] uppercase tracking-widest text-mist/70 mb-1">
              {section.label}
            </p>
            {section.links.map((link) => (
              <NavLink
                key={link.to}
                to={link.to}
                className={({ isActive }) =>
                  `flex items-center gap-2 px-5 py-2 text-sm border-l-2 transition-colors ${
                    isActive
                      ? "border-emerald bg-white/5 text-white font-medium"
                      : "border-transparent text-mist hover:bg-white/5 hover:text-white"
                  }`
                }
              >
                {link.label}
              </NavLink>
            ))}
          </div>
        ))}
      </nav>

      <button
        onClick={logout}
        className="m-4 py-2 rounded-lg border border-white/15 text-sm text-mist hover:bg-white/5 hover:text-white transition-colors"
      >
        Sign out
      </button>
    </aside>
  );
}

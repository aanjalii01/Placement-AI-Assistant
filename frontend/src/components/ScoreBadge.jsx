/**
 * The app's signature visual element: a circular "scorecard" gauge.
 * Used consistently for ATS scores, JD match scores, and interview scores
 * so a score always looks the same wherever it appears in the app.
 *
 * `max` lets the same component represent a 0-100 score or a 0-10 score.
 */
export default function ScoreBadge({ score = 0, max = 100, size = 72, label }) {
  const pct = Math.max(0, Math.min(1, score / max));
  const radius = size / 2 - 6;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference * (1 - pct);

  const color = pct >= 0.75 ? "#1F9D6E" : pct >= 0.5 ? "#E8A33D" : "#E5484D";

  return (
    <div className="flex flex-col items-center gap-1">
      <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`}>
        <circle cx={size / 2} cy={size / 2} r={radius} fill="none" stroke="#CBD3E1" strokeWidth="6" />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke={color}
          strokeWidth="6"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          strokeLinecap="round"
          transform={`rotate(-90 ${size / 2} ${size / 2})`}
        />
        <text
          x="50%"
          y="50%"
          dominantBaseline="middle"
          textAnchor="middle"
          fontFamily="IBM Plex Mono, monospace"
          fontSize={size * 0.24}
          fontWeight="600"
          fill="#12141C"
        >
          {Math.round(score)}
        </text>
      </svg>
      {label && <span className="text-xs text-slate font-mono uppercase tracking-wide">{label}</span>}
    </div>
  );
}

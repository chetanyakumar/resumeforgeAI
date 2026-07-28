import React from 'react';

export default function ScoreCircle({ score = 0, size = 140, strokeWidth = 10, label = 'ATS Match' }) {
  const radius = (size - strokeWidth) / 2;
  const circumference = 2 * Math.PI * radius;
  const normalizedScore = Math.max(0, Math.min(100, score));
  const offset = circumference - (normalizedScore / 100) * circumference;

  const getColor = (s) => {
    if (s >= 80) return { stroke: '#10b981', bg: 'bg-emerald-50 text-emerald-700', text: 'text-emerald-600' };
    if (s >= 65) return { stroke: '#4f46e5', bg: 'bg-indigo-50 text-indigo-700', text: 'text-indigo-600' };
    if (s >= 50) return { stroke: '#f59e0b', bg: 'bg-amber-50 text-amber-700', text: 'text-amber-600' };
    return { stroke: '#f43f5e', bg: 'bg-rose-50 text-rose-700', text: 'text-rose-600' };
  };

  const theme = getColor(normalizedScore);

  return (
    <div className="flex flex-col items-center justify-center">
      <div className="relative inline-flex items-center justify-center" style={{ width: size, height: size }}>
        <svg width={size} height={size} className="transform -rotate-90">
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            stroke="#e2e8f0"
            strokeWidth={strokeWidth}
            fill="transparent"
          />
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            stroke={theme.stroke}
            strokeWidth={strokeWidth}
            strokeDasharray={circumference}
            strokeDashoffset={offset}
            strokeLinecap="round"
            fill="transparent"
            className="transition-all duration-1000 ease-out"
          />
        </svg>

        <div className="absolute inset-0 flex flex-col items-center justify-center text-center">
          <span className={`text-3xl sm:text-4xl font-extrabold tracking-tight ${theme.text}`}>
            {normalizedScore}
          </span>
          <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider">
            / 100
          </span>
        </div>
      </div>
      {label && <p className="text-xs font-semibold text-slate-600 mt-2">{label}</p>}
    </div>
  );
}

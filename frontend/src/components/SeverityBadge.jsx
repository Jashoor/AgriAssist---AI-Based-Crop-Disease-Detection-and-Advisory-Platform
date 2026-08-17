import React from "react";

const SEVERITY_CONFIG = {
  None:     { bg: "bg-forest-50",  border: "border-forest-200", text: "text-forest-700",  bar: "bg-forest-500",  ring: "ring-forest-300" },
  Mild:     { bg: "bg-green-50",   border: "border-green-200",  text: "text-green-700",   bar: "bg-green-400",   ring: "ring-green-300"  },
  Moderate: { bg: "bg-yellow-50",  border: "border-yellow-200", text: "text-yellow-700",  bar: "bg-yellow-400",  ring: "ring-yellow-300" },
  Severe:   { bg: "bg-orange-50",  border: "border-orange-200", text: "text-orange-700",  bar: "bg-orange-500",  ring: "ring-orange-300" },
  Critical: { bg: "bg-red-50",     border: "border-red-200",    text: "text-red-700",     bar: "bg-red-500",     ring: "ring-red-300"    },
};

export default function SeverityBadge({ severity }) {
  if (!severity || !severity.label) return null;

  const cfg = SEVERITY_CONFIG[severity.label] || SEVERITY_CONFIG["Moderate"];
  const pct = severity.percent ?? 0;

  return (
    <div className={`rounded-2xl border p-4 ${cfg.bg} ${cfg.border}`}>
      {/* Header */}
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2">
          <span className="text-xl">{severity.emoji}</span>
          <div>
            <p className="text-xs text-stone-500 font-medium uppercase tracking-wide">Disease Severity</p>
            <p className={`text-lg font-bold ${cfg.text}`}>{severity.label}</p>
          </div>
        </div>
        <div className="text-right">
          <p className={`text-2xl font-bold ${cfg.text}`}>{pct}%</p>
          <p className="text-xs text-stone-400">infected area</p>
        </div>
      </div>

      {/* Progress bar */}
      <div className="h-3 bg-white/70 rounded-full overflow-hidden mb-3 border border-white">
        <div
          className={`h-full ${cfg.bar} rounded-full transition-all duration-1000`}
          style={{ width: `${Math.min(pct, 100)}%` }}
        />
      </div>

      {/* Severity scale */}
      <div className="flex items-center justify-between text-xs text-stone-400 mb-3">
        {["None", "Mild", "Moderate", "Severe", "Critical"].map((s) => (
          <span
            key={s}
            className={`px-1.5 py-0.5 rounded-full transition-all ${
              severity.label === s
                ? `${cfg.text} font-semibold ${cfg.bg} border ${cfg.border}`
                : "text-stone-400"
            }`}
          >
            {s}
          </span>
        ))}
      </div>

      {/* Description */}
      <p className={`text-xs ${cfg.text} leading-relaxed`}>
        {severity.description}
      </p>
    </div>
  );
}
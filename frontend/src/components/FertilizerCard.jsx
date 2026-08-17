import React, { useState } from "react";
import { Sprout, ChevronDown, AlertCircle, Leaf, FlaskConical, Ban } from "lucide-react";

export default function FertilizerCard({ fertilizer }) {
  const [expanded, setExpanded] = useState(false);
  if (!fertilizer || !fertilizer.fertilizers) return null;

  const ferts = Array.isArray(fertilizer.fertilizers) ? fertilizer.fertilizers : [];

  return (
    <div className="bg-gradient-to-br from-emerald-50 to-green-50 border border-emerald-200 rounded-2xl overflow-hidden">
      {/* Header — always visible */}
      <div className="p-4">
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 bg-emerald-700 rounded-lg flex items-center justify-center">
              <Sprout className="w-4 h-4 text-white" />
            </div>
            <div>
              <p className="text-xs text-emerald-600 font-medium uppercase tracking-wide">Fertilizer Recommendation</p>
              <p className="text-sm font-semibold text-emerald-900">{fertilizer.npk || "Balanced NPK"}</p>
            </div>
          </div>
          {!fertilizer.matched && (
            <span className="text-xs bg-yellow-100 text-yellow-700 border border-yellow-200 px-2 py-0.5 rounded-full">
              General guidance
            </span>
          )}
        </div>

        {/* Deficiency row */}
        <div className="bg-white/60 rounded-xl p-3 mb-3">
          <p className="text-xs text-stone-500 mb-1 font-medium">Nutrient Deficiency</p>
          <p className="text-sm text-stone-800 font-medium">{fertilizer.deficiency}</p>
        </div>

        {/* Recommended fertilizers as pills */}
        <div>
          <p className="text-xs text-stone-500 mb-2 font-medium">Recommended Fertilizers</p>
          <div className="flex flex-wrap gap-1.5">
            {ferts.map((f, i) => (
              <span key={i} className="flex items-center gap-1 bg-emerald-100 text-emerald-800 border border-emerald-200 px-2.5 py-1 rounded-full text-xs font-medium">
                <FlaskConical className="w-3 h-3" /> {f}
              </span>
            ))}
          </div>
        </div>
      </div>

      {/* Expand button */}
      <button
        onClick={() => setExpanded(!expanded)}
        className="w-full flex items-center justify-center gap-1.5 py-2.5 border-t border-emerald-200 bg-white/40 hover:bg-white/60 transition-colors text-xs text-emerald-700 font-medium"
      >
        {expanded ? "Show less" : "View application details & organic alternatives"}
        <ChevronDown className={`w-3.5 h-3.5 transition-transform duration-200 ${expanded ? "rotate-180" : ""}`} />
      </button>

      {/* Expandable details */}
      {expanded && (
        <div className="p-4 border-t border-emerald-200 space-y-3 bg-white/30">
          {/* Cause */}
          <div className="flex gap-2.5">
            <AlertCircle className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" />
            <div>
              <p className="text-xs font-semibold text-emerald-800 mb-0.5">Disease Cause</p>
              <p className="text-xs text-stone-600 leading-relaxed">{fertilizer.cause}</p>
            </div>
          </div>

          {/* Application */}
          <div className="flex gap-2.5">
            <Sprout className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" />
            <div>
              <p className="text-xs font-semibold text-emerald-800 mb-0.5">Application Method</p>
              <p className="text-xs text-stone-600 leading-relaxed">{fertilizer.application}</p>
            </div>
          </div>

          {/* Organic */}
          <div className="flex gap-2.5">
            <Leaf className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" />
            <div>
              <p className="text-xs font-semibold text-emerald-800 mb-0.5">Organic Alternatives</p>
              <p className="text-xs text-stone-600 leading-relaxed">{fertilizer.organic}</p>
            </div>
          </div>

          {/* Avoid */}
          <div className="flex gap-2.5">
            <Ban className="w-4 h-4 text-red-500 shrink-0 mt-0.5" />
            <div>
              <p className="text-xs font-semibold text-red-700 mb-0.5">What to Avoid</p>
              <p className="text-xs text-stone-600 leading-relaxed">{fertilizer.avoid}</p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
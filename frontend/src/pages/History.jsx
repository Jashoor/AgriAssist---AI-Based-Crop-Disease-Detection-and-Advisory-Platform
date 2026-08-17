import React, { useState, useEffect, useCallback } from "react";
import { useNavigate } from "react-router-dom";
import {
  Leaf, ArrowLeft, CheckCircle, AlertTriangle,
  History, RefreshCw, Search, X, TrendingUp, Calendar, Globe
} from "lucide-react";
import api from "../utils/api";

// ── Helpers ─────────────────────────────────────────────────────
function formatDate(iso) {
  const d = new Date(iso);
  return d.toLocaleDateString("en-IN", {
    day: "2-digit", month: "short", year: "numeric",
    hour: "2-digit", minute: "2-digit"
  });
}

function confidenceBadge(c) {
  const pct = Math.round(c * 100);
  if (pct >= 80) return "bg-forest-100 text-forest-700 border-forest-200";
  if (pct >= 60) return "bg-earth-100 text-earth-700 border-earth-200";
  return "bg-red-100 text-red-600 border-red-200";
}

// ── History Row ──────────────────────────────────────────────────
function HistoryRow({ item, index, onClick }) {
  const isHealthy = item.disease.toLowerCase().includes("healthy");

  return (
    <div
      onClick={onClick}
      className="bg-white border border-stone-100 rounded-2xl p-4 flex items-center gap-4 cursor-pointer hover:border-forest-300 hover:shadow-md transition-all duration-200 animate-fade-up group"
      style={{ animationDelay: `${Math.min(index * 0.04, 0.4)}s` }}
    >
      {/* Icon */}
      <div className={`w-10 h-10 rounded-xl flex items-center justify-center shrink-0 ${isHealthy ? "bg-forest-100" : "bg-red-100"}`}>
        {isHealthy
          ? <CheckCircle className="w-5 h-5 text-forest-600" />
          : <AlertTriangle className="w-5 h-5 text-red-500" />
        }
      </div>

      {/* Info */}
      <div className="flex-1 min-w-0">
        <p className="text-sm font-semibold text-stone-800 truncate group-hover:text-forest-700 transition-colors">
          {item.disease}
        </p>
        <div className="flex flex-wrap items-center gap-2 mt-0.5">
          <span className="text-xs text-stone-400 flex items-center gap-1">
            <Calendar className="w-3 h-3" /> {formatDate(item.timestamp)}
          </span>
          <span className="text-stone-200">•</span>
          <span className="text-xs text-stone-400 flex items-center gap-1">
            <Globe className="w-3 h-3" /> {item.language}
          </span>
        </div>
      </div>

      {/* Confidence */}
      <span className={`text-xs font-bold px-2.5 py-1 rounded-full border shrink-0 ${confidenceBadge(item.confidence)}`}>
        {Math.round(item.confidence * 100)}%
      </span>

      {/* Severity pill */}
      {item.severity?.label && item.severity.label !== "None" && (
        <span className={`hidden sm:flex items-center gap-1 text-xs font-medium px-2 py-0.5 rounded-full border shrink-0 ${
          item.severity.label === "Mild"     ? "bg-green-50  text-green-700  border-green-200"  :
          item.severity.label === "Moderate" ? "bg-yellow-50 text-yellow-700 border-yellow-200" :
          item.severity.label === "Severe"   ? "bg-orange-50 text-orange-700 border-orange-200" :
                                               "bg-red-50    text-red-700    border-red-200"
        }`}>
          {item.severity.emoji} {item.severity.label}
        </span>
      )}

      {/* Arrow */}
      <div className="w-7 h-7 rounded-lg bg-stone-50 group-hover:bg-forest-50 flex items-center justify-center transition-colors shrink-0">
        <svg className="w-3.5 h-3.5 text-stone-400 group-hover:text-forest-600 transition-colors" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
        </svg>
      </div>
    </div>
  );
}

// ── Main History Page ────────────────────────────────────────────
export default function HistoryPage() {
  const navigate = useNavigate();
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");

  const fetchHistory = useCallback(async () => {
    setLoading(true);
    try {
      const res = await api.get("/api/history");
      setHistory(res.data.history || []);
    } catch (err) {
      console.error("History fetch error:", err);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { fetchHistory(); }, [fetchHistory]);

  const filtered = history.filter((h) =>
    h.disease.toLowerCase().includes(search.toLowerCase()) ||
    h.language.toLowerCase().includes(search.toLowerCase())
  );

  // Stats
  const total    = history.length;
  const diseased = history.filter((h) => !h.disease.toLowerCase().includes("healthy")).length;
  const avgConf  = total > 0 ? Math.round(history.reduce((s, h) => s + h.confidence, 0) / total * 100) : 0;

  // Click handler — navigate to /result with same state shape as a fresh prediction
  const handleOpen = (item) => {
    navigate("/result", {
      state: {
        language: item.language,
        result: {
          disease:          item.disease,
          confidence:       item.confidence,
          advisory:         item.advisory,
          lime_explanation: item.lime_explanation,
          lime_image:       item.lime_image,
          original_image:   item.original_image,
          gradcam_overlay:  item.gradcam_overlay,
          gradcam_heatmap:  item.gradcam_heatmap,
          severity:         item.severity   || {},
          fertilizer:       item.fertilizer || {},
        },
        fromHistory: true,
        timestamp: item.timestamp,
      }
    });
  };

  return (
    <div className="min-h-screen bg-stone-50">
      {/* Navbar */}
      <nav className="bg-white border-b border-stone-100 sticky top-0 z-30">
        <div className="max-w-4xl mx-auto px-4 h-16 flex items-center gap-3">
          <button
            onClick={() => navigate("/dashboard")}
            className="w-9 h-9 flex items-center justify-center rounded-xl hover:bg-stone-100 transition-colors text-stone-600"
          >
            <ArrowLeft className="w-5 h-5" />
          </button>
          <div className="flex items-center gap-2">
            <div className="w-9 h-9 bg-forest-700 rounded-xl flex items-center justify-center">
              <Leaf className="w-5 h-5 text-white" />
            </div>
            <span className="font-display font-semibold text-forest-900">AgriVision</span>
          </div>
          <span className="text-stone-300 mx-1">/</span>
          <span className="text-stone-500 text-sm">Detection History</span>
          <button
            onClick={fetchHistory}
            disabled={loading}
            className="ml-auto w-8 h-8 flex items-center justify-center rounded-xl hover:bg-stone-100 transition-colors text-stone-400"
            title="Refresh"
          >
            <RefreshCw className={`w-4 h-4 ${loading ? "animate-spin" : ""}`} />
          </button>
        </div>
      </nav>

      <main className="max-w-4xl mx-auto px-4 py-8">
        {/* Header */}
        <div className="mb-6 animate-fade-up">
          <h1 className="text-3xl text-stone-900 mb-1">Detection History</h1>
          <p className="text-stone-500">Click any record to view the full analysis report</p>
        </div>

        {/* Stats */}
        {!loading && total > 0 && (
          <div className="grid grid-cols-3 gap-3 mb-6 animate-fade-up" style={{ animationDelay: "0.05s" }}>
            {[
              { label: "Total Scans",      value: total,      icon: <History       className="w-4 h-4 text-forest-600" />, bg: "bg-forest-50 border-forest-100" },
              { label: "Diseases Found",   value: diseased,   icon: <AlertTriangle className="w-4 h-4 text-red-500"    />, bg: "bg-red-50 border-red-100"       },
              { label: "Avg Confidence",   value: `${avgConf}%`, icon: <TrendingUp className="w-4 h-4 text-earth-600" />, bg: "bg-earth-50 border-earth-100"   },
            ].map((s) => (
              <div key={s.label} className={`${s.bg} rounded-2xl p-4 border`}>
                <div className="flex items-center gap-2 mb-1">{s.icon}<span className="text-xs text-stone-500">{s.label}</span></div>
                <p className="text-2xl font-display font-semibold text-stone-800">{s.value}</p>
              </div>
            ))}
          </div>
        )}

        {/* Search */}
        {!loading && total > 0 && (
          <div className="relative mb-5 animate-fade-up" style={{ animationDelay: "0.1s" }}>
            <Search className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-stone-400" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search by disease or language..."
              className="input-field pl-10 pr-10"
            />
            {search && (
              <button onClick={() => setSearch("")} className="absolute right-3.5 top-1/2 -translate-y-1/2 text-stone-400 hover:text-stone-600">
                <X className="w-4 h-4" />
              </button>
            )}
          </div>
        )}

        {/* Content */}
        {loading ? (
          <div className="space-y-3">
            {[...Array(6)].map((_, i) => (
              <div key={i} className="h-20 bg-white rounded-2xl border border-stone-100 shimmer" />
            ))}
          </div>
        ) : total === 0 ? (
          <div className="bg-white border border-stone-100 rounded-2xl p-16 text-center animate-fade-up">
            <div className="w-16 h-16 bg-stone-100 rounded-2xl flex items-center justify-center mx-auto mb-4">
              <History className="w-8 h-8 text-stone-300" />
            </div>
            <p className="text-stone-600 font-semibold mb-1">No history yet</p>
            <p className="text-stone-400 text-sm mb-5">Upload a plant image to start detecting diseases</p>
            <button onClick={() => navigate("/dashboard")} className="btn-primary inline-flex items-center gap-2">
              <Leaf className="w-4 h-4" /> Start Detection
            </button>
          </div>
        ) : filtered.length === 0 ? (
          <div className="bg-white border border-stone-100 rounded-2xl p-10 text-center animate-fade-up">
            <Search className="w-8 h-8 text-stone-300 mx-auto mb-3" />
            <p className="text-stone-500 text-sm">No results for "<strong>{search}</strong>"</p>
            <button onClick={() => setSearch("")} className="text-forest-600 text-sm mt-2 hover:underline">Clear search</button>
          </div>
        ) : (
          <>
            <p className="text-xs text-stone-400 mb-3 animate-fade-up">
              {search ? `${filtered.length} of ${total} records` : `${total} total records`} — click any to open full report
            </p>
            <div className="space-y-3">
              {filtered.map((item, i) => (
                <HistoryRow key={item.id || i} item={item} index={i} onClick={() => handleOpen(item)} />
              ))}
            </div>
          </>
        )}
      </main>
    </div>
  );
}
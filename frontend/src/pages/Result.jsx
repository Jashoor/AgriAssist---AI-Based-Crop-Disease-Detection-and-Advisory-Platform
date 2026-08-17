import React from "react";
import { useLocation, useNavigate } from "react-router-dom";
import {
  ArrowLeft, CheckCircle, AlertTriangle, Leaf,
  Brain, Microscope, BookOpen, Calendar, Globe, Activity
} from "lucide-react";
import HeatmapViewer    from "../components/HeatmapViewer";
import AdvisoryBox      from "../components/AdvisoryBox";
import SeverityBadge    from "../components/SeverityBadge";
import FertilizerCard   from "../components/FertilizerCard";

function ConfidenceBar({ confidence }) {
  const pct   = Math.round(confidence * 100);
  const color = pct >= 80 ? "bg-forest-500" : pct >= 60 ? "bg-earth-400" : "bg-red-400";
  return (
    <div className="space-y-1.5">
      <div className="flex justify-between text-sm">
        <span className="text-stone-500">Confidence</span>
        <span className={`font-bold ${pct >= 80 ? "text-forest-600" : pct >= 60 ? "text-earth-600" : "text-red-500"}`}>{pct}%</span>
      </div>
      <div className="h-2.5 bg-stone-100 rounded-full overflow-hidden">
        <div className={`h-full ${color} rounded-full transition-all duration-1000`} style={{ width: `${pct}%` }} />
      </div>
    </div>
  );
}

function formatDate(iso) {
  return new Date(iso).toLocaleDateString("en-IN", {
    day: "2-digit", month: "short", year: "numeric",
    hour: "2-digit", minute: "2-digit"
  });
}

export default function Result() {
  const { state }  = useLocation();
  const navigate   = useNavigate();

  if (!state?.result) { navigate("/dashboard"); return null; }

  const { result, language, fromHistory, timestamp } = state;
  const isHealthy  = result.disease.toLowerCase().includes("healthy");

  // Normalise field names — handle both old and new backend responses
  const gradcamSrc = result.gradcam_overlay || result.gradcam_image || "";
  const limeSrc    = result.lime_image || "";
  const origSrc    = result.original_image || "";

  return (
    <div className="min-h-screen bg-stone-50">
      {/* Navbar */}
      <nav className="bg-white border-b border-stone-100 sticky top-0 z-30">
        <div className="max-w-6xl mx-auto px-4 h-16 flex items-center gap-3">
          <button
            onClick={() => navigate(fromHistory ? "/history" : "/dashboard")}
            className="w-9 h-9 flex items-center justify-center rounded-xl hover:bg-stone-100 transition-colors text-stone-600"
          >
            <ArrowLeft className="w-5 h-5" />
          </button>
          <div className="flex items-center gap-2">
            <div className="w-9 h-9 bg-forest-700 rounded-xl flex items-center justify-center">
              <Leaf className="w-5 h-5 text-white" />
            </div>
            <span className="font-display font-semibold text-forest-900">CDD</span>
          </div>
          <span className="text-stone-300 mx-1">/</span>
          <span className="text-stone-500 text-sm">
            {fromHistory ? "History — Analysis Report" : "Analysis Result"}
          </span>
        </div>
      </nav>

      <main className="max-w-6xl mx-auto px-4 py-8">
        {/* Disease banner */}
        <div className={`rounded-2xl p-5 mb-6 flex items-start gap-4 animate-fade-up ${isHealthy ? "bg-forest-50 border border-forest-200" : "bg-red-50 border border-red-200"}`}>
          <div className={`w-12 h-12 rounded-xl flex items-center justify-center shrink-0 ${isHealthy ? "bg-forest-100" : "bg-red-100"}`}>
            {isHealthy
              ? <CheckCircle className="w-6 h-6 text-forest-600" />
              : <AlertTriangle className="w-6 h-6 text-red-500" />
            }
          </div>
          <div className="flex-1 min-w-0">
            <p className={`text-xs font-medium uppercase tracking-wide mb-1 ${isHealthy ? "text-forest-600" : "text-red-500"}`}>
              {isHealthy ? "Plant is Healthy" : "Disease Detected"}
            </p>
            <h1 className={`text-2xl sm:text-3xl font-display ${isHealthy ? "text-forest-900" : "text-stone-900"}`}>
              {result.disease}
            </h1>
            {/* Severity inline pill */}
            {result.severity?.label && result.severity.label !== "None" && (
              <div className="flex items-center gap-2 mt-2">
                <span className="text-sm">{result.severity.emoji}</span>
                <span className="text-sm font-medium text-stone-700">
                  Severity: <strong>{result.severity.label}</strong> — {result.severity.percent}% infected area
                </span>
              </div>
            )}
            {fromHistory && (
              <div className="flex flex-wrap items-center gap-3 mt-2">
                {timestamp && (
                  <span className="flex items-center gap-1 text-xs text-stone-400">
                    <Calendar className="w-3 h-3" /> {formatDate(timestamp)}
                  </span>
                )}
                {language && (
                  <span className="flex items-center gap-1 text-xs text-stone-400">
                    <Globe className="w-3 h-3" /> {language}
                  </span>
                )}
              </div>
            )}
          </div>
          <div className="hidden sm:block text-right shrink-0">
            <div className={`text-3xl font-bold ${result.confidence >= 0.8 ? "text-forest-600" : result.confidence >= 0.6 ? "text-earth-600" : "text-red-500"}`}>
              {Math.round(result.confidence * 100)}%
            </div>
            <div className="text-xs text-stone-400">confidence</div>
          </div>
        </div>

        {/* ── Grid ── */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">

          {/* ── LEFT column ── */}
          <div className="space-y-5">

            {/* GradCAM */}
            <div className="card animate-fade-up" style={{ animationDelay: "0.1s" }}>
              <div className="flex items-center gap-2 mb-4">
                <Brain className="w-4 h-4 text-forest-600" />
                <h2 className="font-semibold text-stone-800 text-sm">GradCAM Visualization</h2>
              </div>
              <HeatmapViewer
                originalImage={origSrc}
                gradcamImage={gradcamSrc}
                limeImage={limeSrc}
              />
            </div>

            {/* Confidence */}
            <div className="card animate-fade-up" style={{ animationDelay: "0.15s" }}>
              <ConfidenceBar confidence={result.confidence} />
              <p className="text-xs text-stone-400 mt-2">
                {result.confidence >= 0.8
                  ? "High confidence — reliable prediction"
                  : result.confidence >= 0.6
                  ? "Moderate confidence — consider manual inspection"
                  : "Low confidence — consult an agricultural expert"
                }
              </p>
            </div>

            {/* Severity */}
            {result.severity && (
              <div className="animate-fade-up" style={{ animationDelay: "0.2s" }}>
                <div className="flex items-center gap-2 mb-3">
                  <Activity className="w-4 h-4 text-forest-600" />
                  <h2 className="font-semibold text-stone-800 text-sm">Disease Severity</h2>
                </div>
                <SeverityBadge severity={result.severity} />
              </div>
            )}
          </div>

          {/* ── RIGHT column ── */}
          <div className="space-y-5">

            {/* LIME explanation */}
            <div className="card animate-fade-up" style={{ animationDelay: "0.25s" }}>
              <div className="flex items-center gap-2 mb-3">
                <Microscope className="w-4 h-4 text-forest-600" />
                <h2 className="font-semibold text-stone-800 text-sm">LIME Explanation</h2>
                <span className="badge bg-stone-100 text-stone-500 text-xs ml-auto">Explainable AI</span>
              </div>
              <div className="bg-stone-50 rounded-xl p-4">
                <p className="text-sm text-stone-600 leading-relaxed">{result.lime_explanation}</p>
              </div>
            </div>

            {/* Fertilizer recommendation */}
            {result.fertilizer && !isHealthy && (
              <div className="animate-fade-up" style={{ animationDelay: "0.3s" }}>
                <FertilizerCard fertilizer={result.fertilizer} />
              </div>
            )}

            {/* Advisory */}
            <div className="animate-fade-up" style={{ animationDelay: "0.35s" }}>
              <div className="flex items-center gap-2 mb-3">
                <BookOpen className="w-4 h-4 text-forest-600" />
                <h2 className="font-semibold text-stone-800 text-sm">Advisory & Recommendations</h2>
              </div>
              <AdvisoryBox advisory={result.advisory} language={language} />
            </div>
          </div>
        </div>

        {/* CTA */}
        <div className="mt-6 flex flex-col sm:flex-row gap-3 animate-fade-up" style={{ animationDelay: "0.4s" }}>
          {fromHistory ? (
            <button onClick={() => navigate("/history")} className="btn-primary flex items-center justify-center gap-2">
              <ArrowLeft className="w-4 h-4" /> Back to History
            </button>
          ) : (
            <button onClick={() => navigate("/dashboard")} className="btn-primary flex items-center justify-center gap-2">
              <Leaf className="w-4 h-4" /> Analyze Another Plant
            </button>
          )}
          <button onClick={() => window.print()} className="btn-secondary flex items-center justify-center gap-2">
            Save Report
          </button>
        </div>
      </main>
    </div>
  );
}
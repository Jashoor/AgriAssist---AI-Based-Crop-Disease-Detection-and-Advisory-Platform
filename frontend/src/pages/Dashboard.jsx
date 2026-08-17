import React, { useState, useEffect, useCallback } from "react";
import { useNavigate } from "react-router-dom";
import {
  Leaf, LogOut, Upload, Cpu, Clock, ChevronRight,
  Globe, History, RefreshCw, CheckCircle, AlertTriangle, ArrowRight
} from "lucide-react";
import toast from "react-hot-toast";
import { useAuth } from "../utils/AuthContext";
import api from "../utils/api";
import ImageUpload from "../components/ImageUpload";

function formatDate(iso) {
  const d = new Date(iso);
  return d.toLocaleDateString("en-IN", {
    day: "2-digit", month: "short", year: "numeric",
    hour: "2-digit", minute: "2-digit"
  });
}

function confidenceBadge(c) {
  const pct = Math.round(c * 100);
  if (pct >= 80) return `bg-forest-100 text-forest-700 border-forest-200`;
  if (pct >= 60) return `bg-earth-100 text-earth-700 border-earth-200`;
  return `bg-red-100 text-red-600 border-red-200`;
}

export default function Dashboard() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [image, setImage] = useState(null);
  const [preview, setPreview] = useState(null);
  const [language, setLanguage] = useState("English");
  const [loading, setLoading] = useState(false);
  const [step, setStep] = useState("");
  const [history, setHistory] = useState([]);
  const [historyLoading, setHistoryLoading] = useState(true);

  const fetchHistory = useCallback(async () => {
    setHistoryLoading(true);
    try {
      const res = await api.get("/api/history");
      setHistory(res.data.history || []);
    } catch (err) {
      console.error("History fetch error:", err);
    } finally {
      setHistoryLoading(false);
    }
  }, []);

  useEffect(() => { fetchHistory(); }, [fetchHistory]);

  const handleImageSelect = (file) => {
    setImage(file);
    setPreview(URL.createObjectURL(file));
  };

  const handleClear = () => { setImage(null); setPreview(null); };

  const handlePredict = async () => {
    if (!image) { toast.error("Please upload a plant leaf image first"); return; }
    if (!language.trim()) { toast.error("Please enter an advisory language"); return; }

    setLoading(true);
    const steps = [
      "Preprocessing image...",
      "Running ensemble models...",
      "Generating GradCAM heatmap...",
      "Generating LIME explanation...",
      "Crafting advisory...",
    ];
    let si = 0;
    setStep(steps[0]);
    const iv = setInterval(() => { si = (si + 1) % steps.length; setStep(steps[si]); }, 1200);

    try {
      const fd = new FormData();
      fd.append("image", image);
      fd.append("language", language.trim());
      const res = await api.post("/api/predict", fd, {
        headers: { "Content-Type": "multipart/form-data" },
        timeout: 60000,
      });
      clearInterval(iv);
      fetchHistory();
      navigate("/result", { state: { result: res.data, language: language.trim() } });
    } catch (err) {
      clearInterval(iv);
      toast.error(err.response?.data?.detail || "Prediction failed. Please try again.");
    } finally {
      setLoading(false);
      setStep("");
    }
  };

  // Show only last 5 on dashboard
  const recentHistory = history.slice(0, 5);

  return (
    <div className="min-h-screen bg-stone-50">
      {/* Navbar */}
      <nav className="bg-white border-b border-stone-100 sticky top-0 z-30">
        <div className="max-w-6xl mx-auto px-4 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="w-9 h-9 bg-forest-700 rounded-xl flex items-center justify-center">
              <Leaf className="w-5 h-5 text-white" />
            </div>
            <span className="font-display font-semibold text-forest-900 text-lg">CDD</span>
          </div>
          <div className="flex items-center gap-3">
            <button
              onClick={() => navigate("/history")}
              className="hidden sm:flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-sm text-stone-600 hover:bg-stone-100 transition-colors"
            >
              <History className="w-4 h-4" /> History
            </button>
            <div className="hidden sm:flex flex-col items-end">
              <span className="text-sm font-medium text-stone-800">{user?.name}</span>
              <span className="text-xs text-stone-400">{user?.email}</span>
            </div>
            <button
              onClick={() => { logout(); navigate("/login"); }}
              className="w-9 h-9 flex items-center justify-center rounded-xl hover:bg-stone-100 transition-colors text-stone-500 hover:text-stone-800"
              title="Sign out"
            >
              <LogOut className="w-4 h-4" />
            </button>
          </div>
        </div>
      </nav>

      {/* Main */}
      <main className="max-w-6xl mx-auto px-4 py-8">
        <div className="mb-8 animate-fade-up">
          <h1 className="text-3xl text-stone-900 mb-1">Disease Detection</h1>
          <p className="text-stone-500">Upload a plant leaf image to detect diseases using AI</p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* ── Left col ── */}
          <div className="lg:col-span-2 space-y-5">

            {/* Upload */}
            <div className="card animate-fade-up" style={{ animationDelay: "0.1s" }}>
              <div className="flex items-center gap-2 mb-4">
                <Upload className="w-4 h-4 text-forest-600" />
                <h2 className="font-semibold text-stone-800">Upload Leaf Image</h2>
              </div>
              <ImageUpload onImageSelect={handleImageSelect} preview={preview} onClear={handleClear} />
            </div>

            {/* Language */}
            <div className="card animate-fade-up" style={{ animationDelay: "0.15s" }}>
              <div className="flex items-center gap-2 mb-2">
                <Globe className="w-4 h-4 text-forest-600" />
                <label className="block text-sm font-semibold text-stone-700">Advisory Language</label>
              </div>
              <p className="text-xs text-stone-400 mb-3">
                Type any language — the AI will generate the advisory in that language.
              </p>
              <input
                type="text"
                value={language}
                onChange={(e) => setLanguage(e.target.value)}
                placeholder="e.g. English, Tamil, Hindi, French, Spanish..."
                className="input-field"
              />
              <div className="flex flex-wrap gap-2 mt-3">
                {["English", "Tamil", "Hindi", "Malayalam", "Telugu", "French", "Spanish"].map((l) => (
                  <button
                    key={l}
                    onClick={() => setLanguage(l)}
                    className={`px-3 py-1 rounded-full text-xs font-medium border transition-all duration-150
                      ${language === l
                        ? "bg-forest-700 text-white border-forest-700"
                        : "bg-white text-stone-600 border-stone-200 hover:border-forest-400"}`}
                  >
                    {l}
                  </button>
                ))}
              </div>
            </div>

            {/* Analyze button */}
            <button
              onClick={handlePredict}
              disabled={loading || !image}
              className="btn-primary w-full h-14 text-base flex items-center justify-center gap-3 animate-fade-up"
              style={{ animationDelay: "0.2s" }}
            >
              {loading ? (
                <>
                  <span className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin" />
                  <span className="animate-pulse">{step}</span>
                </>
              ) : (
                <>
                  <Cpu className="w-5 h-5" />
                  Analyze Disease
                  <ChevronRight className="w-5 h-5" />
                </>
              )}
            </button>

            {/* ── Recent History Preview ── */}
            <div className="animate-fade-up" style={{ animationDelay: "0.25s" }}>
              <div className="flex items-center justify-between mb-3">
                <div className="flex items-center gap-2">
                  <History className="w-4 h-4 text-forest-600" />
                  <h2 className="font-semibold text-stone-800 text-sm">Recent Detections</h2>
                  {history.length > 0 && (
                    <span className="badge bg-forest-100 text-forest-700 text-xs">{history.length} total</span>
                  )}
                </div>
                <div className="flex items-center gap-2">
                  <button
                    onClick={fetchHistory}
                    disabled={historyLoading}
                    className="w-7 h-7 flex items-center justify-center rounded-lg hover:bg-stone-100 transition-colors text-stone-400"
                    title="Refresh"
                  >
                    <RefreshCw className={`w-3.5 h-3.5 ${historyLoading ? "animate-spin" : ""}`} />
                  </button>
                  {history.length > 0 && (
                    <button
                      onClick={() => navigate("/history")}
                      className="flex items-center gap-1 text-xs text-forest-600 hover:text-forest-800 font-medium transition-colors"
                    >
                      View All <ArrowRight className="w-3 h-3" />
                    </button>
                  )}
                </div>
              </div>

              {historyLoading ? (
                <div className="space-y-2">
                  {[1, 2, 3].map((i) => (
                    <div key={i} className="h-16 bg-white rounded-2xl border border-stone-100 shimmer" />
                  ))}
                </div>
              ) : history.length === 0 ? (
                <div className="bg-white border border-stone-100 rounded-2xl p-6 text-center">
                  <History className="w-8 h-8 text-stone-200 mx-auto mb-2" />
                  <p className="text-stone-400 text-sm">No detections yet — analyze your first plant!</p>
                </div>
              ) : (
                <div className="space-y-2">
                  {recentHistory.map((item, i) => {
                    const isHealthy = item.disease.toLowerCase().includes("healthy");
                    return (
                      <div
                        key={item.id || i}
                        onClick={() => navigate("/history")}
                        className="bg-white border border-stone-100 rounded-2xl p-3.5 flex items-center gap-3 cursor-pointer hover:border-forest-300 hover:shadow-sm transition-all duration-200 group"
                      >
                        <div className={`w-8 h-8 rounded-xl flex items-center justify-center shrink-0 ${isHealthy ? "bg-forest-100" : "bg-red-100"}`}>
                          {isHealthy
                            ? <CheckCircle className="w-4 h-4 text-forest-600" />
                            : <AlertTriangle className="w-4 h-4 text-red-500" />
                          }
                        </div>
                        <div className="flex-1 min-w-0">
                          <p className="text-sm font-medium text-stone-800 truncate group-hover:text-forest-700 transition-colors">
                            {item.disease}
                          </p>
                          <p className="text-xs text-stone-400">{formatDate(item.timestamp)} · {item.language}</p>
                        </div>
                        <span className={`text-xs font-bold px-2 py-0.5 rounded-full border shrink-0 ${confidenceBadge(item.confidence)}`}>
                          {Math.round(item.confidence * 100)}%
                        </span>
                        <ChevronRight className="w-3.5 h-3.5 text-stone-300 group-hover:text-forest-500 transition-colors shrink-0" />
                      </div>
                    );
                  })}
                  {history.length > 5 && (
                    <button
                      onClick={() => navigate("/history")}
                      className="w-full py-3 rounded-2xl border border-dashed border-stone-200 text-sm text-stone-400 hover:border-forest-300 hover:text-forest-600 transition-all duration-200 flex items-center justify-center gap-2"
                    >
                      <History className="w-4 h-4" />
                      View all {history.length} detections
                    </button>
                  )}
                </div>
              )}
            </div>
          </div>

          {/* ── Right sidebar ── */}
          <div className="space-y-4">
            <div className="card animate-fade-up" style={{ animationDelay: "0.3s" }}>
              <h3 className="font-semibold text-stone-800 mb-3 text-sm">How It Works</h3>
              <ol className="space-y-3">
                {[
                  { n: 1, label: "Upload leaf image", desc: "Take a clear photo of the affected leaf" },
                  { n: 2, label: "Choose language", desc: "Type any language for your advisory" },
                  { n: 3, label: "AI Analysis", desc: "3 deep learning models analyze in ensemble" },
                  { n: 4, label: "Get Advisory", desc: "Receive advice in your chosen language" },
                ].map((s) => (
                  <li key={s.n} className="flex items-start gap-3">
                    <span className="w-6 h-6 bg-forest-100 text-forest-700 rounded-full flex items-center justify-center text-xs font-bold shrink-0 mt-0.5">{s.n}</span>
                    <div>
                      <p className="text-sm font-medium text-stone-700">{s.label}</p>
                      <p className="text-xs text-stone-400">{s.desc}</p>
                    </div>
                  </li>
                ))}
              </ol>
            </div>

            <div className="card animate-fade-up" style={{ animationDelay: "0.35s" }}>
              <h3 className="font-semibold text-stone-800 mb-3 text-sm flex items-center gap-2">
                <Cpu className="w-4 h-4 text-forest-600" /> Models Used
              </h3>
              <div className="space-y-2">
                {["ResNet50", "DenseNet121", "EfficientNetB0"].map((m) => (
                  <div key={m} className="flex items-center justify-between py-1.5 border-b border-stone-50 last:border-0">
                    <span className="text-xs text-stone-600 font-mono">{m}</span>
                    <span className="badge bg-forest-100 text-forest-700">Active</span>
                  </div>
                ))}
              </div>
              <p className="text-xs text-stone-400 mt-2">Soft voting ensemble for highest accuracy</p>
            </div>

            <div className="card animate-fade-up" style={{ animationDelay: "0.4s" }}>
              <h3 className="font-semibold text-stone-800 mb-2 text-sm flex items-center gap-2">
                <Clock className="w-4 h-4 text-forest-600" /> Supported Crops
              </h3>
              <div className="flex flex-wrap gap-1.5">
                {["Tomato", "Potato", "Apple", "Corn", "Grape", "Pepper", "Peach", "Strawberry", "Squash", "Soybean"].map((c) => (
                  <span key={c} className="badge bg-stone-100 text-stone-600 text-xs">{c}</span>
                ))}
              </div>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
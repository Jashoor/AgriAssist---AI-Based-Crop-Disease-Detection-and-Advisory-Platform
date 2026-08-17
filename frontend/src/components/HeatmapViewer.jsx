import React, { useState } from "react";
import { Layers, Image as ImageIcon, Grid } from "lucide-react";

// Safely builds a data URL from a raw base64 string.
// Strips any existing data:... prefix so we never double-wrap it.
function toDataUrl(b64, mime = "image/png") {
  if (!b64 || typeof b64 !== "string" || b64.trim() === "") return null;
  const raw = b64.includes(",") ? b64.split(",")[1] : b64;
  return `data:${mime};base64,${raw}`;
}

export default function HeatmapViewer({ originalImage, gradcamImage, limeImage }) {
  const [view, setView] = useState("overlay");
  const [imgError, setImgError] = useState({});

  const originalSrc = toDataUrl(originalImage, "image/jpeg");
  const gradcamSrc  = toDataUrl(gradcamImage,  "image/png");
  const limeSrc     = toDataUrl(limeImage,      "image/png");

  const tabs = [
    { id: "original", label: "Original",        src: originalSrc, icon: <ImageIcon className="w-3.5 h-3.5" /> },
    { id: "overlay",  label: "GradCAM Overlay",  src: gradcamSrc,  icon: <Layers    className="w-3.5 h-3.5" /> },
    { id: "lime",     label: "LIME Superpixels", src: limeSrc,     icon: <Grid      className="w-3.5 h-3.5" /> },
  ];

  const currentSrc = tabs.find(t => t.id === view)?.src;

  const caption = {
    original: "Original uploaded plant leaf image",
    overlay:  "Warm/red regions = high disease activation (GradCAM)",
    lime:     "Green patches = disease-relevant segments · Dark = irrelevant background (LIME)",
  };

  const legends = {
    overlay: (
      <div className="flex items-center gap-2">
        <div className="flex gap-0.5">
          {["#00008B","#0000ff","#00ff00","#ffff00","#ff0000"].map((c, i) => (
            <div key={i} className="w-5 h-2 rounded-sm" style={{ backgroundColor: c }} />
          ))}
        </div>
        <span className="text-white text-xs">Low → High activation</span>
      </div>
    ),
    lime: (
      <div className="flex items-center gap-4">
        <div className="flex items-center gap-1.5">
          <div className="w-3 h-3 rounded-sm bg-green-400" />
          <span className="text-white text-xs">Disease-relevant</span>
        </div>
        <div className="flex items-center gap-1.5">
          <div className="w-3 h-3 rounded-sm bg-stone-700 border border-stone-500" />
          <span className="text-white text-xs">Irrelevant</span>
        </div>
      </div>
    ),
  };

  return (
    <div className="space-y-3">
      {/* Tabs */}
      <div className="flex gap-1 bg-stone-100 rounded-xl p-1">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => { setView(tab.id); setImgError({}); }}
            disabled={!tab.src}
            className={`
              flex-1 flex items-center justify-center gap-1.5 py-2 px-2 rounded-lg text-xs font-medium transition-all duration-200
              ${view === tab.id
                ? "bg-white text-forest-700 shadow-sm"
                : !tab.src
                ? "text-stone-300 cursor-not-allowed"
                : "text-stone-500 hover:text-stone-700"
              }
            `}
          >
            {tab.icon}
            <span className="hidden sm:inline">{tab.label}</span>
          </button>
        ))}
      </div>

      {/* Image display */}
      <div className="relative rounded-xl overflow-hidden bg-stone-900 aspect-square flex items-center justify-center">
        {currentSrc && !imgError[view] ? (
          <img
            key={view}
            src={currentSrc}
            alt={caption[view]}
            className="w-full h-full object-contain"
            onError={() => setImgError(prev => ({ ...prev, [view]: true }))}
          />
        ) : (
          <div className="text-center text-stone-500 p-6">
            <div className="text-4xl mb-2">🌿</div>
            <p className="text-sm">
              {imgError[view]
                ? "Image failed to load — restart the backend"
                : "Image not available for this record"}
            </p>
          </div>
        )}

        {currentSrc && !imgError[view] && (view === "overlay" || view === "lime") && (
          <div className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-black/70 to-transparent p-3">
            {legends[view]}
          </div>
        )}
      </div>

      <p className="text-xs text-stone-400 text-center leading-relaxed">
        {caption[view]}
      </p>
    </div>
  );
}
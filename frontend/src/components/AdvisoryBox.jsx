import React from "react";
import { BookOpen, ChevronRight } from "lucide-react";

const LANG_FLAGS = {
  english: "🇬🇧",
  tamil: "🇮🇳",
  malayalam: "🇮🇳",
};

const LANG_NAMES = {
  english: "English",
  tamil: "Tamil",
  malayalam: "Malayalam",
};

function formatAdvisory(text) {
  if (!text) return null;

  return text.split("\n").map((line, i) => {
    const trimmed = line.trim();
    if (!trimmed) return <div key={i} className="h-2" />;

    // Bold headings like **Cause:**
    if (trimmed.startsWith("**") && trimmed.endsWith("**")) {
      const content = trimmed.slice(2, -2);
      return (
        <h4 key={i} className="font-semibold text-forest-800 mt-3 mb-1 text-sm">
          {content}
        </h4>
      );
    }

    // Bullet points
    if (trimmed.startsWith("•") || trimmed.startsWith("-")) {
      return (
        <div key={i} className="flex items-start gap-2 text-sm text-stone-600 py-0.5">
          <ChevronRight className="w-3.5 h-3.5 text-forest-500 mt-0.5 shrink-0" />
          <span>{trimmed.replace(/^[•-]\s*/, "")}</span>
        </div>
      );
    }

    return <p key={i} className="text-sm text-stone-600 leading-relaxed">{trimmed}</p>;
  });
}

export default function AdvisoryBox({ advisory, language }) {
  if (!advisory) return null;

  return (
    <div className="bg-gradient-to-br from-forest-50 to-leaf-light/30 rounded-2xl p-5 border border-forest-100">
      <div className="flex items-center gap-2 mb-4">
        <div className="w-8 h-8 bg-forest-700 rounded-lg flex items-center justify-center">
          <BookOpen className="w-4 h-4 text-white" />
        </div>
        <div>
          <h3 className="font-semibold text-forest-900 text-sm">AI Advisory</h3>
          <p className="text-xs text-stone-500">
            {LANG_FLAGS[language]} {LANG_NAMES[language]}
          </p>
        </div>
      </div>

      <div className="space-y-0.5">
        {formatAdvisory(advisory)}
      </div>
    </div>
  );
}

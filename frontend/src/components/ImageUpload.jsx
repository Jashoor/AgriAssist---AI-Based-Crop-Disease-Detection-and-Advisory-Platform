import React, { useRef, useState } from "react";
import { Upload, X, ImageIcon } from "lucide-react";

export default function ImageUpload({ onImageSelect, preview, onClear }) {
  const inputRef = useRef(null);
  const [dragging, setDragging] = useState(false);

  const handleFile = (file) => {
    if (!file) return;
    if (!file.type.startsWith("image/")) {
      alert("Please upload an image file.");
      return;
    }
    onImageSelect(file);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setDragging(false);
    handleFile(e.dataTransfer.files[0]);
  };

  return (
    <div className="space-y-3">
      {!preview ? (
        <div
          onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
          onDragLeave={() => setDragging(false)}
          onDrop={handleDrop}
          onClick={() => inputRef.current?.click()}
          className={`
            border-2 border-dashed rounded-2xl p-10 text-center cursor-pointer transition-all duration-200
            ${dragging
              ? "border-forest-500 bg-forest-50 scale-[1.01]"
              : "border-stone-200 bg-stone-50 hover:border-forest-400 hover:bg-forest-50"
            }
          `}
        >
          <div className="flex flex-col items-center gap-3">
            <div className={`w-14 h-14 rounded-2xl flex items-center justify-center transition-colors ${dragging ? "bg-forest-100" : "bg-white border border-stone-100"}`}>
              <Upload className={`w-6 h-6 ${dragging ? "text-forest-600" : "text-stone-400"}`} />
            </div>
            <div>
              <p className="font-medium text-stone-700">
                {dragging ? "Drop your image here" : "Upload plant leaf image"}
              </p>
              <p className="text-sm text-stone-400 mt-1">Drag & drop or click to browse</p>
              <p className="text-xs text-stone-300 mt-1">PNG, JPG, JPEG supported</p>
            </div>
          </div>
          <input ref={inputRef} type="file" accept="image/*" className="hidden" onChange={(e) => handleFile(e.target.files[0])} />
        </div>
      ) : (
        <div className="relative rounded-2xl overflow-hidden border border-stone-100 shadow-sm group">
          <img src={preview} alt="Plant leaf preview" className="w-full h-64 object-cover" />
          <div className="absolute inset-0 bg-black/0 group-hover:bg-black/10 transition-colors" />
          <button
            onClick={onClear}
            className="absolute top-3 right-3 w-8 h-8 bg-white rounded-full flex items-center justify-center shadow-md hover:bg-red-50 transition-colors"
          >
            <X className="w-4 h-4 text-stone-600" />
          </button>
          <div className="absolute bottom-3 left-3">
            <span className="badge bg-forest-700 text-white">
              <ImageIcon className="w-3 h-3" /> Image ready
            </span>
          </div>
        </div>
      )}
    </div>
  );
}

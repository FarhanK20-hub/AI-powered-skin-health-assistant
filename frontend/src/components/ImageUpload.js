"use client";

import { useState, useRef } from "react";

export default function ImageUpload({ onImageSelect }) {
  const [preview, setPreview] = useState(null);
  const [isDragging, setIsDragging] = useState(false);
  const [fileName, setFileName] = useState("");
  const inputRef = useRef(null);

  function handleFile(file) {
    if (!file || !file.type.startsWith("image/")) return;
    setFileName(file.name);
    const reader = new FileReader();
    reader.onload = (e) => setPreview(e.target.result);
    reader.readAsDataURL(file);
    onImageSelect(file);
  }

  function handleDrop(e) {
    e.preventDefault();
    setIsDragging(false);
    const file = e.dataTransfer.files[0];
    handleFile(file);
  }

  function handleChange(e) {
    const file = e.target.files[0];
    handleFile(file);
  }

  function removeImage(e) {
    e.stopPropagation();
    setPreview(null);
    setFileName("");
    onImageSelect(null);
    if (inputRef.current) inputRef.current.value = "";
  }

  return (
    <div>
      <label className="text-[12px] font-medium uppercase tracking-wider text-[var(--color-text-muted)] block mb-2">
        Skin Image (optional)
      </label>

      {!preview ? (
        <div
          onDragOver={(e) => { e.preventDefault(); setIsDragging(true); }}
          onDragLeave={() => setIsDragging(false)}
          onDrop={handleDrop}
          onClick={() => inputRef.current?.click()}
          className={`
            relative cursor-pointer rounded-xl border-2 border-dashed p-8
            flex flex-col items-center justify-center gap-3 transition-all duration-200
            ${isDragging
              ? "border-[var(--color-accent)] bg-[var(--color-accent-soft)]"
              : "border-[var(--color-border)] hover:border-[var(--color-accent)] hover:bg-[var(--color-bg-subtle)]"
            }
          `}
        >
          <div className="w-12 h-12 rounded-full bg-[var(--color-accent-soft)] flex items-center justify-center">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="var(--color-accent)" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
              <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4"/>
              <polyline points="17 8 12 3 7 8"/>
              <line x1="12" y1="3" x2="12" y2="15"/>
            </svg>
          </div>
          <div className="text-center">
            <p className="text-sm font-medium text-[var(--color-text)]">
              Drop your image here, or <span className="text-[var(--color-accent)]">browse</span>
            </p>
            <p className="text-xs text-[var(--color-text-muted)] mt-1">
              PNG, JPG, HEIC up to 10MB
            </p>
          </div>
          <input
            ref={inputRef}
            type="file"
            accept="image/*"
            onChange={handleChange}
            className="hidden"
          />
        </div>
      ) : (
        <div className="relative rounded-xl overflow-hidden border border-[var(--color-border)] animate-scale-in">
          <img
            src={preview}
            alt="Uploaded skin image"
            className="w-full h-56 object-cover"
          />
          <div className="absolute inset-0 bg-gradient-to-t from-black/60 to-transparent flex items-end p-4">
            <div className="flex items-center justify-between w-full">
              <span className="text-xs text-white/90 font-medium bg-white/20 backdrop-blur-sm px-3 py-1 rounded-full">
                ✓ {fileName}
              </span>
              <button
                onClick={removeImage}
                className="text-xs text-white/80 hover:text-white bg-white/20 backdrop-blur-sm px-3 py-1 rounded-full transition-colors"
              >
                ✕ Remove
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

"use client";

import Link from "next/link";
import { useState, useEffect } from "react";

export default function Navbar() {
  const [dark, setDark] = useState(false);
  const [scrolled, setScrolled] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);

  useEffect(() => {
    setDark(document.documentElement.classList.contains("dark"));
    const handleScroll = () => setScrolled(window.scrollY > 10);
    window.addEventListener("scroll", handleScroll);
    return () => window.removeEventListener("scroll", handleScroll);
  }, []);

  function toggleDark() {
    const next = !dark;
    setDark(next);
    document.documentElement.classList.toggle("dark", next);
    localStorage.setItem("dermsight-theme", next ? "dark" : "light");
  }

  return (
    <header
      className={`sticky top-0 z-50 transition-all duration-300 ${
        scrolled
          ? "bg-[var(--color-bg)]/90 backdrop-blur-xl shadow-[0_1px_0_var(--color-border)]"
          : "bg-[var(--color-bg)]"
      }`}
    >
      <div className="max-w-6xl mx-auto px-5 h-16 flex items-center justify-between">
        {/* Logo */}
        <Link href="/" className="flex items-center gap-2.5 group">
          <div className="w-8 h-8 rounded-lg bg-[var(--color-accent)] flex items-center justify-center transition-transform group-hover:scale-105">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
              <circle cx="12" cy="12" r="10"/>
              <path d="M12 16v-4M12 8h.01"/>
            </svg>
          </div>
          <span className="text-[15px] font-semibold tracking-tight text-[var(--color-text)]">
            Derm<span className="text-[var(--color-accent)]">Sight</span>
          </span>
          <span className="hidden sm:inline-block text-[10px] font-medium tracking-wider uppercase px-2 py-0.5 rounded-full border border-[var(--color-accent)]/30 text-[var(--color-accent)] bg-[var(--color-accent-soft)]">
            AI Assistant
          </span>
        </Link>

        {/* Desktop Nav */}
        <nav className="hidden md:flex items-center gap-6">
          <Link href="/" className="text-[13px] font-medium text-[var(--color-text-secondary)] hover:text-[var(--color-text)] transition-colors">
            Home
          </Link>
          <Link href="/analyze" className="text-[13px] font-medium text-[var(--color-text-secondary)] hover:text-[var(--color-text)] transition-colors">
            Analyze
          </Link>
          <Link href="/about" className="text-[13px] font-medium text-[var(--color-text-secondary)] hover:text-[var(--color-text)] transition-colors">
            About
          </Link>
          <button
            onClick={toggleDark}
            className="w-8 h-8 rounded-lg border border-[var(--color-border)] flex items-center justify-center hover:bg-[var(--color-bg-subtle)] transition-colors"
            aria-label="Toggle dark mode"
          >
            {dark ? (
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" className="text-[var(--color-text-muted)]"><circle cx="12" cy="12" r="5"/><path d="M12 1v2M12 21v2M4.22 4.22l1.42 1.42M18.36 18.36l1.42 1.42M1 12h2M21 12h2M4.22 19.78l1.42-1.42M18.36 5.64l1.42-1.42"/></svg>
            ) : (
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" className="text-[var(--color-text-muted)]"><path d="M21 12.79A9 9 0 1111.21 3 7 7 0 0021 12.79z"/></svg>
            )}
          </button>
          <Link
            href="/analyze"
            className="text-[13px] font-semibold px-4 py-2 rounded-lg bg-[var(--color-accent)] text-white hover:bg-[var(--color-accent-hover)] transition-all hover:shadow-md"
          >
            Start Analysis →
          </Link>
        </nav>

        {/* Mobile Menu Button */}
        <button
          onClick={() => setMobileOpen(!mobileOpen)}
          className="md:hidden w-8 h-8 flex items-center justify-center"
          aria-label="Menu"
        >
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" className="text-[var(--color-text)]">
            {mobileOpen ? <path d="M18 6L6 18M6 6l12 12"/> : <path d="M3 12h18M3 6h18M3 18h18"/>}
          </svg>
        </button>
      </div>

      {/* Mobile Menu */}
      {mobileOpen && (
        <div className="md:hidden border-t border-[var(--color-border)] bg-[var(--color-bg)] animate-fade-in">
          <div className="px-5 py-4 flex flex-col gap-3">
            <Link href="/" onClick={() => setMobileOpen(false)} className="text-sm text-[var(--color-text-secondary)] py-2">Home</Link>
            <Link href="/analyze" onClick={() => setMobileOpen(false)} className="text-sm text-[var(--color-text-secondary)] py-2">Analyze</Link>
            <Link href="/about" onClick={() => setMobileOpen(false)} className="text-sm text-[var(--color-text-secondary)] py-2">About</Link>
            <div className="flex items-center gap-3 pt-2">
              <button onClick={toggleDark} className="text-sm text-[var(--color-text-muted)]">
                {dark ? "☀️ Light Mode" : "🌙 Dark Mode"}
              </button>
            </div>
            <Link href="/analyze" onClick={() => setMobileOpen(false)} className="text-center text-sm font-semibold px-4 py-2.5 rounded-lg bg-[var(--color-accent)] text-white mt-1">
              Start Analysis →
            </Link>
          </div>
        </div>
      )}
    </header>
  );
}

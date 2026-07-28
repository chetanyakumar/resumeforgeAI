import React from 'react';
import { ShieldCheck, Sparkles } from 'lucide-react';

export default function Footer() {
  return (
    <footer className="bg-white border-t border-slate-200 mt-auto py-8 text-slate-500 text-sm">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col md:flex-row items-center justify-between gap-4">
        <div className="flex items-center gap-2">
          <div className="w-6 h-6 rounded-md bg-indigo-600 flex items-center justify-center text-white text-xs font-bold">
            RF
          </div>
          <span className="font-semibold text-slate-700">ResumeForge AI</span>
          <span className="text-slate-300">|</span>
          <span className="text-xs text-slate-400">Zero Hallucination Guaranteed</span>
        </div>

        <div className="flex items-center gap-2 text-xs text-slate-500 bg-slate-50 border border-slate-200 px-3 py-1.5 rounded-full">
          <ShieldCheck className="w-4 h-4 text-emerald-600" />
          <span>Factual Integrity Engine • Never Invents Fake Skills or Dates</span>
        </div>

        <p className="text-xs text-slate-400">
          © {new Date().getFullYear()} ResumeForge AI. All rights reserved.
        </p>
      </div>
    </footer>
  );
}

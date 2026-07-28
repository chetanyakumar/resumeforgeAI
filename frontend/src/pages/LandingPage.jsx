import React from 'react';
import { Link } from 'react-router-dom';
import { Sparkles, ShieldCheck, Target, ArrowRight, FileCheck, Award, Zap, CheckCircle } from 'lucide-react';
import Button from '../components/common/Button';

export default function LandingPage() {
  return (
    <div className="space-y-16 py-8">
      {/* Hero Section */}
      <section className="text-center max-w-4xl mx-auto space-y-6 pt-6">
        <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-indigo-50 border border-indigo-100 text-indigo-700 text-xs font-semibold">
          <Sparkles className="w-3.5 h-3.5" />
          <span>Next-Generation AI Resume Optimization</span>
        </div>

        <h1 className="text-4xl sm:text-5xl font-extrabold text-slate-900 tracking-tight leading-[1.15]">
          Tailor Your Resume for Any Job. <br />
          <span className="bg-gradient-to-r from-indigo-600 to-blue-600 bg-clip-text text-transparent">
            100% Truthful. Zero Hallucination.
          </span>
        </h1>

        <p className="text-lg text-slate-600 max-w-2xl mx-auto font-normal leading-relaxed">
          ResumeForge AI analyzes your resume against target job descriptions, calculates transparent ATS scores, identifies missing skills, and rewrites bullet points without fabricating experience.
        </p>

        <div className="flex flex-col sm:flex-row items-center justify-center gap-4 pt-2">
          <Link to="/upload">
            <Button size="lg" icon={ArrowRight} className="w-full sm:w-auto px-8">
              Start Free Resume Analysis
            </Button>
          </Link>
          <Link to="/dashboard">
            <Button variant="secondary" size="lg" className="w-full sm:w-auto">
              View Dashboard Demo
            </Button>
          </Link>
        </div>

        <div className="pt-4 flex flex-wrap items-center justify-center gap-6 text-xs text-slate-500 font-medium">
          <span className="flex items-center gap-1.5">
            <CheckCircle className="w-4 h-4 text-emerald-500" /> PDF & DOCX Parsing
          </span>
          <span className="flex items-center gap-1.5">
            <CheckCircle className="w-4 h-4 text-emerald-500" /> Explainable 7-Part ATS Score
          </span>
          <span className="flex items-center gap-1.5">
            <CheckCircle className="w-4 h-4 text-emerald-500" /> Side-by-Side Verification
          </span>
        </div>
      </section>

      {/* Trust & Guarantee Banner */}
      <section className="bg-white border border-slate-200 rounded-2xl p-6 sm:p-8 max-w-5xl mx-auto shadow-sm">
        <div className="flex flex-col md:flex-row items-center gap-6">
          <div className="w-14 h-14 rounded-2xl bg-emerald-50 border border-emerald-200 flex items-center justify-center text-emerald-600 shrink-0">
            <ShieldCheck className="w-8 h-8" />
          </div>
          <div className="space-y-1 text-center md:text-left flex-1">
            <h3 className="text-lg font-bold text-slate-900">
              Strict Truthful AI Guarantee
            </h3>
            <p className="text-sm text-slate-600 leading-relaxed">
              Unlike generic AI tools that invent fake jobs, dates, or certifications, ResumeForge AI strictly preserves your authentic experience while optimizing impact metrics, clarity, and job-relevant keywords.
            </p>
          </div>
        </div>
      </section>

      {/* Feature Cards Grid */}
      <section className="max-w-6xl mx-auto">
        <div className="text-center mb-10 space-y-2">
          <h2 className="text-2xl sm:text-3xl font-bold text-slate-900">
            How ResumeForge AI Works
          </h2>
          <p className="text-slate-500 text-sm">
            Four simple steps to double your interview callback rates.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="bg-white border border-slate-200 rounded-xl p-6 space-y-4 hover:border-indigo-200 transition-colors shadow-sm">
            <div className="w-10 h-10 rounded-lg bg-indigo-50 text-indigo-600 flex items-center justify-center font-bold">
              1
            </div>
            <h3 className="text-base font-bold text-slate-900">Upload & Parse</h3>
            <p className="text-sm text-slate-600 leading-relaxed">
              Upload your PDF or DOCX resume. PyMuPDF and docx parsers clean and structure your text instantaneously.
            </p>
          </div>

          <div className="bg-white border border-slate-200 rounded-xl p-6 space-y-4 hover:border-indigo-200 transition-colors shadow-sm">
            <div className="w-10 h-10 rounded-lg bg-indigo-50 text-indigo-600 flex items-center justify-center font-bold">
              2
            </div>
            <h3 className="text-base font-bold text-slate-900">Paste Job Description</h3>
            <p className="text-sm text-slate-600 leading-relaxed">
              Provide your target role details. Our NLP agent extracts required skills, preferred tools, and key responsibilities.
            </p>
          </div>

          <div className="bg-white border border-slate-200 rounded-xl p-6 space-y-4 hover:border-indigo-200 transition-colors shadow-sm">
            <div className="w-10 h-10 rounded-lg bg-indigo-50 text-indigo-600 flex items-center justify-center font-bold">
              3
            </div>
            <h3 className="text-base font-bold text-slate-900">ATS Score & Review</h3>
            <p className="text-sm text-slate-600 leading-relaxed">
              Get an explainable 0-100 ATS score breakdown, matched vs missing skills, and side-by-side suggested edits.
            </p>
          </div>
        </div>
      </section>
    </div>
  );
}

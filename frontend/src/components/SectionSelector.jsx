import React, { useState } from 'react';
import { Sparkles, X, CheckSquare, Square, FileText, Wrench, Briefcase, FolderGit2 } from 'lucide-react';
import Button from './common/Button';

export default function SectionSelector({ isOpen, onClose, onGenerate, isLoading = false }) {
  const [selectedSections, setSelectedSections] = useState({
    summary: true,
    skills: true,
    experience: true,
    projects: true,
  });

  if (!isOpen) return null;

  const toggleSection = (key) => {
    setSelectedSections((prev) => ({
      ...prev,
      [key]: !prev[key],
    }));
  };

  const activeCount = Object.values(selectedSections).filter(Boolean).length;

  const handleConfirm = () => {
    const chosen = Object.keys(selectedSections).filter((key) => selectedSections[key]);
    if (chosen.length === 0) return;
    onGenerate(chosen);
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-xs animate-in fade-in duration-200">
      <div className="bg-white rounded-3xl max-w-lg w-full p-6 sm:p-8 shadow-2xl border border-slate-100 space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between border-b border-slate-100 pb-4">
          <div className="flex items-center gap-2.5">
            <div className="w-10 h-10 rounded-2xl bg-purple-100 text-purple-700 flex items-center justify-center font-bold">
              <Sparkles className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-lg font-extrabold text-slate-900">Tailor Resume Sections</h3>
              <p className="text-xs text-slate-500">Select sections to optimize against target job</p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-2 text-slate-400 hover:text-slate-600 rounded-xl hover:bg-slate-100 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Section Checkboxes */}
        <div className="space-y-3">
          <label
            onClick={() => toggleSection('summary')}
            className={`flex items-center justify-between p-4 rounded-2xl border cursor-pointer transition-all ${
              selectedSections.summary
                ? 'border-purple-300 bg-purple-50/40 ring-2 ring-purple-100'
                : 'border-slate-200 bg-slate-50/50 hover:border-slate-300'
            }`}
          >
            <div className="flex items-center gap-3">
              <div className="p-2 rounded-xl bg-purple-100 text-purple-700">
                <FileText className="w-4 h-4" />
              </div>
              <div>
                <span className="font-bold text-sm text-slate-900">Professional Summary</span>
                <p className="text-xs text-slate-500">Concise 4-line summary with verified skills</p>
              </div>
            </div>
            {selectedSections.summary ? (
              <CheckSquare className="w-5 h-5 text-purple-600 shrink-0" />
            ) : (
              <Square className="w-5 h-5 text-slate-300 shrink-0" />
            )}
          </label>

          <label
            onClick={() => toggleSection('skills')}
            className={`flex items-center justify-between p-4 rounded-2xl border cursor-pointer transition-all ${
              selectedSections.skills
                ? 'border-purple-300 bg-purple-50/40 ring-2 ring-purple-100'
                : 'border-slate-200 bg-slate-50/50 hover:border-slate-300'
            }`}
          >
            <div className="flex items-center gap-3">
              <div className="p-2 rounded-xl bg-indigo-100 text-indigo-700">
                <Wrench className="w-4 h-4" />
              </div>
              <div>
                <span className="font-bold text-sm text-slate-900">Skills Optimizer</span>
                <p className="text-xs text-slate-500">Reorder & group existing skills by relevance</p>
              </div>
            </div>
            {selectedSections.skills ? (
              <CheckSquare className="w-5 h-5 text-purple-600 shrink-0" />
            ) : (
              <Square className="w-5 h-5 text-slate-300 shrink-0" />
            )}
          </label>

          <label
            onClick={() => toggleSection('experience')}
            className={`flex items-center justify-between p-4 rounded-2xl border cursor-pointer transition-all ${
              selectedSections.experience
                ? 'border-purple-300 bg-purple-50/40 ring-2 ring-purple-100'
                : 'border-slate-200 bg-slate-50/50 hover:border-slate-300'
            }`}
          >
            <div className="flex items-center gap-3">
              <div className="p-2 rounded-xl bg-emerald-100 text-emerald-700">
                <Briefcase className="w-4 h-4" />
              </div>
              <div>
                <span className="font-bold text-sm text-slate-900">Work Experience</span>
                <p className="text-xs text-slate-500">Enhance action verbs (15-30 words, 100% metrics)</p>
              </div>
            </div>
            {selectedSections.experience ? (
              <CheckSquare className="w-5 h-5 text-purple-600 shrink-0" />
            ) : (
              <Square className="w-5 h-5 text-slate-300 shrink-0" />
            )}
          </label>

          <label
            onClick={() => toggleSection('projects')}
            className={`flex items-center justify-between p-4 rounded-2xl border cursor-pointer transition-all ${
              selectedSections.projects
                ? 'border-purple-300 bg-purple-50/40 ring-2 ring-purple-100'
                : 'border-slate-200 bg-slate-50/50 hover:border-slate-300'
            }`}
          >
            <div className="flex items-center gap-3">
              <div className="p-2 rounded-xl bg-sky-100 text-sky-700">
                <FolderGit2 className="w-4 h-4" />
              </div>
              <div>
                <span className="font-bold text-sm text-slate-900">Technical Projects</span>
                <p className="text-xs text-slate-500">Rank & polish descriptions without adding tech</p>
              </div>
            </div>
            {selectedSections.projects ? (
              <CheckSquare className="w-5 h-5 text-purple-600 shrink-0" />
            ) : (
              <Square className="w-5 h-5 text-slate-300 shrink-0" />
            )}
          </label>
        </div>

        {/* Footer actions */}
        <div className="flex items-center justify-between pt-4 border-t border-slate-100">
          <span className="text-xs text-slate-500 font-medium">
            {activeCount} of 4 sections selected
          </span>

          <div className="flex items-center gap-3">
            <Button onClick={onClose} variant="secondary" size="md">
              Cancel
            </Button>
            <Button
              onClick={handleConfirm}
              isLoading={isLoading}
              disabled={activeCount === 0 || isLoading}
              icon={Sparkles}
              variant="primary"
              size="md"
              className="bg-purple-600 hover:bg-purple-700 text-white shadow-md px-6"
            >
              Generate Tailored Resume
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
}

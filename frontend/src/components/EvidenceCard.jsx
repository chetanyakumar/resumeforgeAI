import React, { useState } from 'react';
import { FileText, ChevronDown, ChevronUp, Link2 } from 'lucide-react';

export default function EvidenceCard({ evidence = [] }) {
  const [expanded, setExpanded] = useState(true);

  if (!evidence || evidence.length === 0) {
    return (
      <div className="p-3 rounded-lg bg-amber-50/70 border border-amber-200 text-xs text-amber-800 flex items-center gap-2">
        <FileText className="w-4 h-4 text-amber-600 shrink-0" />
        <span>No explicit ground-truth evidence attached to this suggestion.</span>
      </div>
    );
  }

  return (
    <div className="rounded-lg border border-purple-100 bg-purple-50/40 overflow-hidden text-xs">
      <button
        onClick={() => setExpanded(!expanded)}
        className="w-full px-3 py-2 flex items-center justify-between font-semibold text-purple-900 hover:bg-purple-100/50 transition-colors"
      >
        <span className="flex items-center gap-1.5 text-purple-700">
          <Link2 className="w-3.5 h-3.5" /> Resume Ground-Truth Evidence ({evidence.length})
        </span>
        {expanded ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
      </button>

      {expanded && (
        <div className="p-3 pt-1 space-y-2 border-t border-purple-100/80">
          {evidence.map((ev, idx) => (
            <div key={idx} className="bg-white p-2.5 rounded-md border border-purple-100 shadow-2xs space-y-1">
              <div className="text-[10px] font-bold uppercase tracking-wider text-purple-600">
                Source Section: {ev.section}
              </div>
              <p className="text-slate-700 italic font-mono text-[11px] leading-relaxed">
                "{ev.text}"
              </p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

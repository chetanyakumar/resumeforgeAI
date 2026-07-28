import React from 'react';
import { History, Calendar, Layout, Award, CheckSquare, Square, Eye } from 'lucide-react';
import Badge from './common/Badge';
import Button from './common/Button';

export default function VersionTimeline({
  versions = [],
  selectedA,
  selectedB,
  onSelectA,
  onSelectB,
  onViewSnapshot,
}) {
  if (!versions || versions.length === 0) {
    return (
      <div className="p-8 text-center bg-white rounded-2xl border border-slate-200 text-slate-400 text-xs">
        No saved version snapshots available. Click "Save Snapshot" in the preview toolbar to save a version.
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {versions.map((ver) => {
        const isA = selectedA === ver.version_id;
        const isB = selectedB === ver.version_id;

        return (
          <div
            key={ver.version_id}
            className={`p-5 rounded-2xl border transition-all bg-white shadow-2xs space-y-3 ${
              isA || isB ? 'border-purple-500 ring-2 ring-purple-100' : 'border-slate-200'
            }`}
          >
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-3">
              <div className="flex items-center gap-2">
                <span className="w-8 h-8 rounded-xl bg-purple-100 text-purple-800 font-extrabold text-xs flex items-center justify-center">
                  v{ver.version_number}
                </span>
                <div>
                  <h4 className="text-sm font-bold text-slate-900">{ver.notes || `Version ${ver.version_number}`}</h4>
                  <div className="flex items-center gap-3 text-[11px] text-slate-400">
                    <span className="flex items-center gap-1">
                      <Calendar className="w-3 h-3 text-purple-600" /> {ver.created_at}
                    </span>
                    <span className="flex items-center gap-1 capitalize">
                      <Layout className="w-3 h-3 text-purple-600" /> {ver.template} Template
                    </span>
                  </div>
                </div>
              </div>

              {ver.ats_score !== null && ver.ats_score !== undefined && (
                <Badge variant="success" className="px-2.5 py-1 text-xs">
                  ATS Score: {ver.ats_score}%
                </Badge>
              )}
            </div>

            {/* Selection Controls for Version Comparison */}
            <div className="flex flex-wrap items-center justify-between gap-2 pt-1 text-xs">
              <div className="flex items-center gap-2">
                <button
                  onClick={() => onSelectA(ver.version_id)}
                  className={`px-3 py-1 rounded-lg font-semibold flex items-center gap-1.5 transition-colors ${
                    isA ? 'bg-purple-600 text-white' : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
                  }`}
                >
                  {isA ? <CheckSquare className="w-3.5 h-3.5" /> : <Square className="w-3.5 h-3.5" />}
                  Set Version A
                </button>

                <button
                  onClick={() => onSelectB(ver.version_id)}
                  className={`px-3 py-1 rounded-lg font-semibold flex items-center gap-1.5 transition-colors ${
                    isB ? 'bg-indigo-600 text-white' : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
                  }`}
                >
                  {isB ? <CheckSquare className="w-3.5 h-3.5" /> : <Square className="w-3.5 h-3.5" />}
                  Set Version B
                </button>
              </div>

              <Button
                onClick={() => onViewSnapshot(ver)}
                variant="ghost"
                size="sm"
                icon={Eye}
                className="text-purple-600 hover:bg-purple-50"
              >
                Preview Snapshot
              </Button>
            </div>
          </div>
        );
      })}
    </div>
  );
}

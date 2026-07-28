import React, { useState } from 'react';
import { Check, X, Edit2, RotateCcw, Sparkles, AlertCircle, Eye } from 'lucide-react';
import Button from './common/Button';
import Badge from './common/Badge';
import RiskBadge from './RiskBadge';
import EvidenceCard from './EvidenceCard';
import DiffViewer from './DiffViewer';

export default function SuggestionCard({
  suggestion,
  onAccept,
  onReject,
  onEdit,
  onRestore,
  isUpdating = false,
}) {
  const [isEditing, setIsEditing] = useState(false);
  const [editedText, setEditedText] = useState(suggestion.edited_text || suggestion.suggested_text);
  const [showDiff, setShowDiff] = useState(false);

  const status = suggestion.status || 'pending';
  const activeText = suggestion.edited_text || suggestion.suggested_text;

  const handleSaveEdit = () => {
    onEdit(suggestion.change_id, editedText);
    setIsEditing(false);
  };

  const handleCancelEdit = () => {
    setEditedText(suggestion.edited_text || suggestion.suggested_text);
    setIsEditing(false);
  };

  return (
    <div
      className={`rounded-2xl border transition-all duration-200 p-6 space-y-5 bg-white shadow-sm ${
        status === 'accepted'
          ? 'border-emerald-300 ring-2 ring-emerald-100 bg-emerald-50/10'
          : status === 'rejected'
          ? 'border-slate-200 bg-slate-50/60 opacity-75'
          : status === 'edited'
          ? 'border-purple-300 ring-2 ring-purple-100'
          : 'border-slate-200 hover:border-purple-200'
      }`}
    >
      {/* Top Header: Section Tag, Status Badge, Risk Badge */}
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-3">
        <div className="flex items-center gap-2">
          <span className="px-3 py-1 rounded-full bg-purple-50 text-purple-700 text-xs font-bold uppercase tracking-wider border border-purple-100">
            {suggestion.section}
          </span>
          <RiskBadge
            riskLevel={suggestion.risk_level}
            verificationRequired={suggestion.verification_required}
          />
        </div>

        <div className="flex items-center gap-2">
          {status === 'accepted' && (
            <Badge variant="success" className="px-2.5 py-1 text-xs">
              Accepted
            </Badge>
          )}
          {status === 'rejected' && (
            <Badge variant="danger" className="px-2.5 py-1 text-xs">
              Rejected
            </Badge>
          )}
          {status === 'edited' && (
            <Badge variant="purple" className="px-2.5 py-1 text-xs bg-purple-100 text-purple-800">
              Customized
            </Badge>
          )}
          {status === 'pending' && (
            <Badge variant="warning" className="px-2.5 py-1 text-xs">
              Review Pending
            </Badge>
          )}
        </div>
      </div>

      {/* 1. Original Text */}
      <div className="space-y-1.5">
        <div className="text-xs font-semibold text-slate-500 uppercase tracking-wider flex items-center justify-between">
          <span>Original Text</span>
          <button
            onClick={() => setShowDiff(!showDiff)}
            className="text-xs text-purple-600 hover:text-purple-700 font-medium flex items-center gap-1"
          >
            <Eye className="w-3.5 h-3.5" /> {showDiff ? 'Hide Diff' : 'View Diff'}
          </button>
        </div>
        <div className="p-3.5 bg-slate-50 rounded-xl border border-slate-200 text-xs text-slate-700 leading-relaxed font-mono">
          {suggestion.original_text}
        </div>
      </div>

      {/* Word-level Diff Viewer toggle */}
      {showDiff && (
        <div className="space-y-1.5">
          <div className="text-xs font-semibold text-purple-700 uppercase tracking-wider">
            Word-by-Word Diff
          </div>
          <DiffViewer originalText={suggestion.original_text} suggestedText={activeText} />
        </div>
      )}

      {/* 2. Suggested Text (or Edit textarea) */}
      <div className="space-y-1.5">
        <div className="text-xs font-semibold text-purple-700 uppercase tracking-wider flex items-center gap-1.5">
          <Sparkles className="w-3.5 h-3.5" /> AI Suggested Improvement
        </div>

        {isEditing ? (
          <div className="space-y-2">
            <textarea
              value={editedText}
              onChange={(e) => setEditedText(e.target.value)}
              rows={4}
              className="w-full p-3.5 text-xs text-slate-900 border border-purple-300 rounded-xl focus:ring-2 focus:ring-purple-500 focus:outline-none font-mono leading-relaxed"
            />
            <div className="flex items-center gap-2 justify-end">
              <Button onClick={handleCancelEdit} variant="secondary" size="sm">
                Cancel
              </Button>
              <Button onClick={handleSaveEdit} variant="primary" size="sm">
                Save & Verify Edit
              </Button>
            </div>
          </div>
        ) : (
          <div className="p-3.5 bg-purple-50/50 rounded-xl border border-purple-200 text-xs text-slate-900 leading-relaxed font-mono font-medium">
            {activeText}
          </div>
        )}
      </div>

      {/* 3. Reason & Keywords Added */}
      <div className="space-y-2 bg-slate-50/80 p-3.5 rounded-xl border border-slate-200/80 text-xs">
        <div className="text-slate-800">
          <span className="font-bold text-slate-900">Reason: </span>
          {suggestion.reason}
        </div>

        {suggestion.keywords_added && suggestion.keywords_added.length > 0 && (
          <div className="flex flex-wrap items-center gap-1.5 pt-1">
            <span className="text-[11px] font-semibold text-slate-500">Keywords Incorporated:</span>
            {suggestion.keywords_added.map((kw, idx) => (
              <Badge key={idx} variant="primary" size="sm">
                +{kw}
              </Badge>
            ))}
          </div>
        )}
      </div>

      {/* 4. Evidence */}
      <EvidenceCard evidence={suggestion.evidence} />

      {/* 5. Actions: Accept, Reject, Edit, Restore */}
      <div className="flex flex-wrap items-center justify-between gap-3 pt-2 border-t border-slate-100">
        <div className="flex items-center gap-2">
          {status !== 'accepted' && (
            <Button
              onClick={() => onAccept(suggestion.change_id)}
              disabled={isUpdating}
              variant="primary"
              size="sm"
              icon={Check}
              className="bg-emerald-600 hover:bg-emerald-700 text-white border-none shadow-xs"
            >
              Accept
            </Button>
          )}

          {status !== 'rejected' && (
            <Button
              onClick={() => onReject(suggestion.change_id)}
              disabled={isUpdating}
              variant="secondary"
              size="sm"
              icon={X}
              className="text-rose-600 hover:bg-rose-50 border-rose-200"
            >
              Reject
            </Button>
          )}

          {!isEditing && (
            <Button
              onClick={() => setIsEditing(true)}
              disabled={isUpdating}
              variant="secondary"
              size="sm"
              icon={Edit2}
            >
              Edit
            </Button>
          )}
        </div>

        {(status === 'accepted' || status === 'rejected' || status === 'edited') && (
          <Button
            onClick={() => onRestore(suggestion.change_id)}
            disabled={isUpdating}
            variant="ghost"
            size="sm"
            icon={RotateCcw}
            className="text-slate-500 hover:text-slate-700"
          >
            Restore Pending
          </Button>
        )}
      </div>
    </div>
  );
}

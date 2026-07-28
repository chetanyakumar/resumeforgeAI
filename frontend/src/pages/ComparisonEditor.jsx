import React, { useState, useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { Sparkles, ArrowRight, CheckCircle2, Filter, ShieldAlert, RotateCcw, AlertTriangle, Layers } from 'lucide-react';
import Card from '../components/common/Card';
import Button from '../components/common/Button';
import Badge from '../components/common/Badge';
import Alert from '../components/common/Alert';
import LoadingSpinner from '../components/common/LoadingSpinner';
import SuggestionCard from '../components/SuggestionCard';
import { TailoringService } from '../services/api';
import { useApp } from '../context/AppContext';

export default function ComparisonEditor() {
  const navigate = useNavigate();
  const { id: routeTailoringId } = useParams();
  const { currentTailoring, setCurrentTailoring, setFinalTailoredResume } = useApp();

  const [loading, setLoading] = useState(false);
  const [assembling, setAssembling] = useState(false);
  const [error, setError] = useState(null);
  const [updatingChangeId, setUpdatingChangeId] = useState(null);

  // Filters
  const [sectionFilter, setSectionFilter] = useState('all');
  const [riskFilter, setRiskFilter] = useState('all');

  useEffect(() => {
    if (routeTailoringId && (!currentTailoring || currentTailoring.tailoring_id !== routeTailoringId)) {
      fetchTailoringSession(routeTailoringId);
    }
  }, [routeTailoringId]);

  const fetchTailoringSession = async (tailoringId) => {
    setLoading(true);
    setError(null);
    try {
      const data = await TailoringService.getTailoring(tailoringId);
      if (data) {
        setCurrentTailoring(data);
      }
    } catch (err) {
      setError(err.message || 'Failed to fetch tailoring session.');
    } finally {
      setLoading(false);
    }
  };

  const handleUpdateChange = async (changeId, status, editedText = null) => {
    if (!currentTailoring) return;
    setUpdatingChangeId(changeId);
    try {
      const updatedSession = await TailoringService.updateChange(
        currentTailoring.tailoring_id,
        changeId,
        { status, edited_text: editedText }
      );
      setCurrentTailoring(updatedSession);
    } catch (err) {
      setError(err.message || 'Failed to update suggestion status.');
    } finally {
      setUpdatingChangeId(null);
    }
  };

  const handleAccept = (changeId) => handleUpdateChange(changeId, 'accepted');
  const handleReject = (changeId) => handleUpdateChange(changeId, 'rejected');
  const handleEdit = (changeId, editedText) => handleUpdateChange(changeId, 'edited', editedText);
  const handleRestore = (changeId) => handleUpdateChange(changeId, 'pending');

  const handleAcceptAllLowRisk = async () => {
    if (!currentTailoring || !currentTailoring.suggestions) return;
    setLoading(true);
    try {
      for (const sug of currentTailoring.suggestions) {
        if (sug.risk_level === 'low' && !sug.verification_required && sug.status === 'pending') {
          await TailoringService.updateChange(currentTailoring.tailoring_id, sug.change_id, {
            status: 'accepted',
          });
        }
      }
      await fetchTailoringSession(currentTailoring.tailoring_id);
    } catch (err) {
      setError(err.message || 'Failed to bulk accept suggestions.');
    } finally {
      setLoading(false);
    }
  };

  const handleAssembleFinalResume = async () => {
    if (!currentTailoring) return;
    setAssembling(true);
    setError(null);
    try {
      const finalResumeData = await TailoringService.assembleResume(currentTailoring.tailoring_id);
      setFinalTailoredResume(finalResumeData);
      navigate(`/preview/${currentTailoring.tailoring_id}`);
    } catch (err) {
      setError(err.message || 'Failed to assemble final resume.');
    } finally {
      setAssembling(false);
    }
  };

  const suggestions = currentTailoring?.suggestions || [];

  // Filter suggestions
  const filteredSuggestions = suggestions.filter((sug) => {
    if (sectionFilter !== 'all' && sug.section !== sectionFilter) return false;
    if (riskFilter === 'high' && !sug.verification_required && sug.risk_level !== 'high') return false;
    if (riskFilter === 'low' && (sug.verification_required || sug.risk_level === 'high')) return false;
    return true;
  });

  const acceptedCount = suggestions.filter((s) => s.status === 'accepted' || s.status === 'edited').length;
  const pendingCount = suggestions.filter((s) => s.status === 'pending').length;

  if (loading && !currentTailoring) {
    return (
      <Card className="p-12 text-center my-12">
        <LoadingSpinner size="lg" label="Loading tailoring comparison session..." />
      </Card>
    );
  }

  return (
    <div className="max-w-6xl mx-auto space-y-8 py-6">
      {/* Header Banner */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-slate-200 pb-6">
        <div>
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-purple-50 border border-purple-100 text-purple-700 text-xs font-semibold mb-2">
            <Sparkles className="w-3.5 h-3.5" /> Truthful Side-by-Side Comparison Editor
          </div>
          <h1 className="text-3xl font-extrabold text-slate-900">Review & Verify Resume Suggestions</h1>
          <p className="text-slate-500 text-sm mt-1">
            Accept, edit, or reject AI improvements. Ground-truth evidence is enforced for every suggestion.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <Button
            onClick={handleAcceptAllLowRisk}
            disabled={loading || pendingCount === 0}
            variant="secondary"
            size="md"
            icon={CheckCircle2}
          >
            Accept All Low Risk
          </Button>

          <Button
            onClick={handleAssembleFinalResume}
            isLoading={assembling}
            disabled={assembling || suggestions.length === 0}
            icon={ArrowRight}
            variant="primary"
            size="md"
            className="bg-purple-600 hover:bg-purple-700 text-white px-6 shadow-md"
          >
            Build Final Resume
          </Button>
        </div>
      </div>

      {error && (
        <Alert
          type="error"
          title="Comparison Editor Error"
          message={error}
          onClose={() => setError(null)}
        />
      )}

      {/* Progress & Stat Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-4 gap-4">
        <div className="p-4 bg-white rounded-2xl border border-slate-200 shadow-2xs space-y-1">
          <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Total Suggestions</span>
          <div className="text-2xl font-extrabold text-slate-900">{suggestions.length}</div>
        </div>

        <div className="p-4 bg-emerald-50/50 rounded-2xl border border-emerald-200 shadow-2xs space-y-1">
          <span className="text-xs font-semibold text-emerald-700 uppercase tracking-wider">Accepted / Edited</span>
          <div className="text-2xl font-extrabold text-emerald-800">{acceptedCount}</div>
        </div>

        <div className="p-4 bg-amber-50/50 rounded-2xl border border-amber-200 shadow-2xs space-y-1">
          <span className="text-xs font-semibold text-amber-700 uppercase tracking-wider">Review Pending</span>
          <div className="text-2xl font-extrabold text-amber-800">{pendingCount}</div>
        </div>

        <div className="p-4 bg-purple-50/50 rounded-2xl border border-purple-200 shadow-2xs space-y-1">
          <span className="text-xs font-semibold text-purple-700 uppercase tracking-wider">Session ID</span>
          <div className="text-sm font-bold text-purple-900 font-mono truncate">
            {currentTailoring?.tailoring_id?.slice(0, 14) || '—'}
          </div>
        </div>
      </div>

      {/* Filter Controls Bar */}
      <div className="flex flex-wrap items-center justify-between gap-4 p-4 bg-white rounded-2xl border border-slate-200 shadow-2xs">
        <div className="flex flex-wrap items-center gap-3">
          <span className="text-xs font-bold text-slate-700 flex items-center gap-1.5 uppercase tracking-wider">
            <Filter className="w-3.5 h-3.5 text-purple-600" /> Filter Section:
          </span>
          {['all', 'summary', 'skills', 'experience', 'projects'].map((sec) => (
            <button
              key={sec}
              onClick={() => setSectionFilter(sec)}
              className={`px-3 py-1.5 rounded-xl text-xs font-semibold capitalize transition-colors ${
                sectionFilter === sec
                  ? 'bg-purple-600 text-white shadow-xs'
                  : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
              }`}
            >
              {sec}
            </button>
          ))}
        </div>

        <div className="flex items-center gap-2">
          <span className="text-xs font-bold text-slate-700 uppercase tracking-wider">Risk Level:</span>
          <button
            onClick={() => setRiskFilter(riskFilter === 'high' ? 'all' : 'high')}
            className={`px-3 py-1.5 rounded-xl text-xs font-semibold transition-colors ${
              riskFilter === 'high'
                ? 'bg-rose-600 text-white shadow-xs'
                : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
            }`}
          >
            Verification Required
          </button>
        </div>
      </div>

      {/* Suggestion Cards Stack */}
      {filteredSuggestions.length > 0 ? (
        <div className="space-y-6">
          {filteredSuggestions.map((sug) => (
            <SuggestionCard
              key={sug.change_id}
              suggestion={sug}
              onAccept={handleAccept}
              onReject={handleReject}
              onEdit={handleEdit}
              onRestore={handleRestore}
              isUpdating={updatingChangeId === sug.change_id}
            />
          ))}
        </div>
      ) : (
        <Card className="p-12 text-center space-y-3">
          <Layers className="w-10 h-10 text-slate-300 mx-auto" />
          <h3 className="text-base font-bold text-slate-800">No suggestions match current filter.</h3>
          <p className="text-xs text-slate-400">Try changing or clearing active section/risk filters.</p>
        </Card>
      )}

      {/* Floating Action Banner at bottom */}
      <div className="sticky bottom-6 z-40 bg-slate-900 text-white rounded-2xl p-4 sm:p-6 shadow-2xl flex items-center justify-between gap-4 border border-slate-800">
        <div className="space-y-0.5">
          <div className="text-sm font-bold text-white flex items-center gap-2">
            <Sparkles className="w-4 h-4 text-purple-400" /> Ready to assemble final resume?
          </div>
          <p className="text-xs text-slate-400">
            {acceptedCount} suggestion(s) will be merged into your final tailored resume JSON.
          </p>
        </div>

        <Button
          onClick={handleAssembleFinalResume}
          isLoading={assembling}
          disabled={assembling || suggestions.length === 0}
          icon={ArrowRight}
          variant="primary"
          size="lg"
          className="bg-purple-600 hover:bg-purple-500 text-white px-8 shrink-0 shadow-lg"
        >
          Build Final Resume
        </Button>
      </div>
    </div>
  );
}

import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { History, ArrowLeft, GitCompare, Sparkles, CheckCircle2, AlertCircle, Layers } from 'lucide-react';
import Card from '../components/common/Card';
import Button from '../components/common/Button';
import Alert from '../components/common/Alert';
import LoadingSpinner from '../components/common/LoadingSpinner';
import VersionTimeline from '../components/VersionTimeline';
import DiffViewer from '../components/DiffViewer';
import { VersionService } from '../services/api';
import { useApp } from '../context/AppContext';

export default function VersionHistory() {
  const navigate = useNavigate();
  const { setFinalTailoredResume } = useApp();

  const [versions, setVersions] = useState([]);
  const [loading, setLoading] = useState(false);
  const [comparing, setComparing] = useState(false);
  const [error, setError] = useState(null);

  const [selectedA, setSelectedA] = useState(null);
  const [selectedB, setSelectedB] = useState(null);
  const [comparisonResult, setComparisonResult] = useState(null);

  useEffect(() => {
    fetchVersions();
  }, []);

  const fetchVersions = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await VersionService.listVersions();
      setVersions(data || []);
      if (data && data.length >= 2) {
        setSelectedA(data[0].version_id);
        setSelectedB(data[1].version_id);
      } else if (data && data.length === 1) {
        setSelectedA(data[0].version_id);
      }
    } catch (err) {
      setError(err.message || 'Failed to fetch version history.');
    } finally {
      setLoading(false);
    }
  };

  const handleCompare = async () => {
    if (!selectedA || !selectedB) {
      setError('Please select both Version A and Version B to compare.');
      return;
    }

    setComparing(true);
    setError(null);
    try {
      const result = await VersionService.compareVersions({
        version_a_id: selectedA,
        version_b_id: selectedB,
      });
      setComparisonResult(result);
    } catch (err) {
      setError(err.message || 'Failed to compare versions.');
    } finally {
      setComparing(false);
    }
  };

  const handleViewSnapshot = (versionObj) => {
    if (versionObj?.resume_data) {
      setFinalTailoredResume(versionObj.resume_data);
      navigate(`/preview/snapshot?version=${versionObj.version_id}`);
    }
  };

  return (
    <div className="max-w-6xl mx-auto py-6 space-y-8">
      {/* Header Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-200 pb-6">
        <div>
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-purple-50 border border-purple-100 text-purple-700 text-xs font-semibold mb-2">
            <History className="w-3.5 h-3.5" /> Version History & Comparison Engine
          </div>
          <h1 className="text-3xl font-extrabold text-slate-900">Saved Resume Versions</h1>
          <p className="text-slate-500 text-sm mt-1">
            Compare past resume versions side-by-side to track score improvements and changes.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <Button onClick={() => navigate(-1)} icon={ArrowLeft} variant="secondary">
            Back
          </Button>

          <Button
            onClick={handleCompare}
            isLoading={comparing}
            disabled={!selectedA || !selectedB || comparing}
            icon={GitCompare}
            variant="primary"
            className="bg-purple-600 hover:bg-purple-700 text-white shadow-md"
          >
            Compare Selected Versions
          </Button>
        </div>
      </div>

      {error && (
        <Alert
          type="error"
          title="Version History Error"
          message={error}
          onClose={() => setError(null)}
        />
      )}

      {loading ? (
        <Card className="p-12 text-center my-12">
          <LoadingSpinner size="lg" label="Loading version history..." />
        </Card>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Left Column: Version List */}
          <div className="lg:col-span-1 space-y-4">
            <h3 className="text-sm font-bold text-slate-900 uppercase tracking-wider flex items-center justify-between">
              <span>Saved Snapshots ({versions.length})</span>
            </h3>

            <VersionTimeline
              versions={versions}
              selectedA={selectedA}
              selectedB={selectedB}
              onSelectA={setSelectedA}
              onSelectB={setSelectedB}
              onViewSnapshot={handleViewSnapshot}
            />
          </div>

          {/* Right Column: Version Comparison Area */}
          <div className="lg:col-span-2 space-y-6">
            {comparisonResult ? (
              <div className="space-y-6 animate-in fade-in duration-200">
                <Card
                  title={`Comparing v${comparisonResult.version_a.version_number} vs v${comparisonResult.version_b.version_number}`}
                  subtitle={`Template A: ${comparisonResult.version_a.template} • Template B: ${comparisonResult.version_b.template}`}
                >
                  <div className="space-y-6">
                    {/* Summary Comparison */}
                    <div className="space-y-2">
                      <div className="text-xs font-bold uppercase tracking-wider text-purple-800">
                        Professional Summary Comparison
                      </div>
                      <DiffViewer
                        originalText={comparisonResult.version_b.resume_data.professional_summary || ''}
                        suggestedText={comparisonResult.version_a.resume_data.professional_summary || ''}
                      />
                    </div>

                    {/* Skills Comparison */}
                    <div className="space-y-2">
                      <div className="text-xs font-bold uppercase tracking-wider text-purple-800">
                        Technical Skills Comparison
                      </div>
                      <DiffViewer
                        originalText={
                          (comparisonResult.version_b.resume_data.skills?.technical || []).join(', ')
                        }
                        suggestedText={
                          (comparisonResult.version_a.resume_data.skills?.technical || []).join(', ')
                        }
                      />
                    </div>
                  </div>
                </Card>
              </div>
            ) : (
              <Card className="p-12 text-center space-y-4">
                <GitCompare className="w-12 h-12 text-purple-400 mx-auto" />
                <div className="space-y-1 max-w-sm mx-auto">
                  <h4 className="text-base font-bold text-slate-900">Select 2 Versions to Compare</h4>
                  <p className="text-xs text-slate-500">
                    Pick Version A and Version B from the left timeline and click "Compare Selected Versions".
                  </p>
                </div>
              </Card>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

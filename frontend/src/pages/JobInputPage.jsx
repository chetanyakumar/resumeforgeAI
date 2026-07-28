import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Briefcase, Building2, FileText, Sparkles, ArrowRight, RefreshCw, AlertCircle, Award } from 'lucide-react';
import Button from '../components/common/Button';
import Card from '../components/common/Card';
import Alert from '../components/common/Alert';
import Badge from '../components/common/Badge';
import LoadingSpinner from '../components/common/LoadingSpinner';
import JobAnalysisView from '../components/job/JobAnalysisView';
import { JobService } from '../services/api';
import { useApp } from '../context/AppContext';

export default function JobInputPage() {
  const navigate = useNavigate();
  const { currentResume, parsedResume, jobAnalysis, setJobAnalysis } = useApp();

  const [jobTitle, setJobTitle] = useState(jobAnalysis?.job_title || '');
  const [companyName, setCompanyName] = useState(jobAnalysis?.company_name || '');
  const [jobDescription, setJobDescription] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const MIN_LENGTH = 50;
  const MAX_LENGTH = 10000;

  const charCount = jobDescription.trim().length;

  const handleAnalyze = async (e) => {
    e.preventDefault();
    setError(null);

    if (!jobTitle.trim()) {
      setError('Please enter a target job title.');
      return;
    }

    if (!jobDescription.trim()) {
      setError('Please paste the job description text.');
      return;
    }

    if (charCount < MIN_LENGTH) {
      setError(`Job description is too short (${charCount} characters). Please enter at least ${MIN_LENGTH} characters for accurate analysis.`);
      return;
    }

    if (charCount > MAX_LENGTH) {
      setError(`Job description exceeds maximum limit of ${MAX_LENGTH} characters.`);
      return;
    }

    setLoading(true);

    try {
      const response = await JobService.analyzeJobDescription({
        job_title: jobTitle.trim(),
        company_name: companyName.trim() || null,
        job_description: jobDescription.trim(),
      });

      if (response && response.job_analysis) {
        setJobAnalysis({
          ...response.job_analysis,
          job_id: response.job_id,
        });
      }
    } catch (err) {
      setError(err.message || 'Failed to analyze job description. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setJobDescription('');
    setError(null);
  };

  return (
    <div className="max-w-4xl mx-auto space-y-8 py-6">
      {/* Header */}
      <div className="text-center space-y-2">
        <h1 className="text-3xl font-extrabold text-slate-900">Job Description Analysis</h1>
        <p className="text-slate-500 text-sm max-w-xl mx-auto">
          Paste the target job posting to extract required skills, preferred tools, responsibilities, and ATS keywords.
        </p>
      </div>

      {error && (
        <Alert
          type="error"
          title="Validation Error"
          message={error}
          onClose={() => setError(null)}
        />
      )}

      {/* Form Card */}
      <Card title="Target Role Information" subtitle="Provide job details for AI NLP analysis">
        <form onSubmit={handleAnalyze} className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
            <div>
              <label className="block text-xs font-semibold uppercase tracking-wider text-slate-700 mb-1">
                Job Title <span className="text-rose-500">*</span>
              </label>
              <input
                type="text"
                value={jobTitle}
                onChange={(e) => setJobTitle(e.target.value)}
                placeholder="e.g. Senior Backend Developer"
                required
                className="w-full px-3.5 py-2.5 bg-white border border-slate-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 transition-colors"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold uppercase tracking-wider text-slate-700 mb-1">
                Company Name <span className="text-slate-400 font-normal">(Optional)</span>
              </label>
              <input
                type="text"
                value={companyName}
                onChange={(e) => setCompanyName(e.target.value)}
                placeholder="e.g. Acme Corp"
                className="w-full px-3.5 py-2.5 bg-white border border-slate-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 transition-colors"
              />
            </div>
          </div>

          <div>
            <div className="flex items-center justify-between mb-1">
              <label className="block text-xs font-semibold uppercase tracking-wider text-slate-700">
                Job Description Text <span className="text-rose-500">*</span>
              </label>
              <span
                className={`text-xs font-mono font-medium ${
                  charCount < MIN_LENGTH && charCount > 0
                    ? 'text-amber-600'
                    : charCount > MAX_LENGTH
                    ? 'text-rose-600'
                    : 'text-slate-400'
                }`}
              >
                {charCount.toLocaleString()} / {MAX_LENGTH.toLocaleString()} chars
                {charCount < MIN_LENGTH && charCount > 0 && ` (Min ${MIN_LENGTH})`}
              </span>
            </div>
            <textarea
              rows={8}
              value={jobDescription}
              onChange={(e) => setJobDescription(e.target.value)}
              placeholder="Paste full job description text here including requirements, responsibilities, and qualifications..."
              required
              className="w-full p-4 bg-white border border-slate-300 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 transition-colors custom-scrollbar leading-relaxed"
            ></textarea>
          </div>

          <div className="flex items-center justify-between pt-2">
            <Button variant="ghost" type="button" onClick={handleReset} disabled={loading}>
              Clear
            </Button>
            <Button
              type="submit"
              isLoading={loading}
              disabled={loading || !jobTitle.trim() || charCount < MIN_LENGTH}
              icon={Sparkles}
              className="px-6"
            >
              Analyze Job Description
            </Button>
          </div>
        </form>
      </Card>

      {/* Analysis Output View */}
      {loading && (
        <LoadingSpinner label="Analyzing job description and extracting ATS keywords..." size="lg" />
      )}

      {jobAnalysis && !loading && (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-lg font-bold text-slate-900 flex items-center gap-2">
              <Sparkles className="w-5 h-5 text-indigo-600" /> Extracted Job Analysis
            </h3>
            <Badge variant="success">Analysis Complete</Badge>
          </div>
          <JobAnalysisView data={jobAnalysis} />

          <div className="flex items-center justify-between pt-4">
            <Button variant="secondary" onClick={() => navigate('/upload')}>
              View Parsed Resume
            </Button>
            <Button
              icon={Award}
              onClick={() => navigate('/analysis/new')}
              className="px-8 bg-indigo-600 hover:bg-indigo-700 text-white shadow-md"
            >
              Run ATS Analysis
            </Button>
          </div>
        </div>
      )}
    </div>
  );
}

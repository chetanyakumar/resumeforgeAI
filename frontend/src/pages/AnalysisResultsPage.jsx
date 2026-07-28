import React, { useState, useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { Sparkles, CheckCircle2, AlertTriangle, XCircle, Info, ShieldCheck, ArrowRight, RefreshCw, FileText, Briefcase, Award, Zap, Layers, AlertCircle } from 'lucide-react';
import Card from '../components/common/Card';
import Button from '../components/common/Button';
import Badge from '../components/common/Badge';
import Alert from '../components/common/Alert';
import ScoreCircle from '../components/common/ScoreCircle';
import LoadingSpinner from '../components/common/LoadingSpinner';
import { AnalysisService, TailoringService } from '../services/api';
import { useApp } from '../context/AppContext';
import SectionSelector from '../components/SectionSelector';

export default function AnalysisResultsPage() {
  const navigate = useNavigate();
  const { id: routeAnalysisId } = useParams();
  const { currentResume, parsedResume, jobAnalysis, currentAnalysis, setCurrentAnalysis, setCurrentTailoring } = useApp();

  const [loading, setLoading] = useState(false);
  const [stepIndex, setStepIndex] = useState(0);
  const [error, setError] = useState(null);
  const [activeSkillTab, setActiveSkillTab] = useState('matched_required');
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [isTailoringLoading, setIsTailoringLoading] = useState(false);

  const PROGRESS_STEPS = [
    'Comparing skills',
    'Checking keywords',
    'Analyzing experience',
    'Reviewing projects',
    'Calculating ATS score',
    'Preparing recommendations',
  ];

  // Fetch analysis if ID is passed in route
  useEffect(() => {
    if (routeAnalysisId && routeAnalysisId !== 'new' && (!currentAnalysis || currentAnalysis.analysis_id !== routeAnalysisId)) {
      fetchAnalysis(routeAnalysisId);
    }
  }, [routeAnalysisId]);

  const fetchAnalysis = async (analysisId) => {
    setLoading(true);
    setError(null);
    try {
      const data = await AnalysisService.getAnalysis(analysisId);
      if (data) {
        setCurrentAnalysis(data);
      }
    } catch (err) {
      setError(err.message || 'Failed to fetch ATS analysis results.');
    } finally {
      setLoading(false);
    }
  };

  const handleRunAnalysis = async () => {
    const resumeId = currentResume?.resume_id;
    const jobId = jobAnalysis?.job_id;

    if (!resumeId) {
      setError('No parsed resume available. Please upload and parse a resume first.');
      return;
    }

    if (!jobId) {
      setError('No analyzed job posting available. Please input and analyze a job description first.');
      return;
    }

    setLoading(true);
    setError(null);
    setStepIndex(0);

    // Simulate progress label transitions
    const stepInterval = setInterval(() => {
      setStepIndex((prev) => (prev < PROGRESS_STEPS.length - 1 ? prev + 1 : prev));
    }, 600);

    try {
      const response = await AnalysisService.createAnalysis({
        resume_id: resumeId,
        job_id: jobId,
      });

      if (response && response.overall_score !== undefined) {
        setCurrentAnalysis(response);
      }
    } catch (err) {
      setError(err.message || 'ATS Analysis failed. Please try again.');
    } finally {
      clearInterval(stepInterval);
      setLoading(false);
    }
  };

  const handleGenerateTailoring = async (chosenSections) => {
    if (!currentAnalysis?.analysis_id) {
      setError('No active ATS Analysis found. Please run ATS analysis first.');
      return;
    }
    setIsTailoringLoading(true);
    setError(null);
    try {
      const response = await TailoringService.createTailoring({
        analysis_id: currentAnalysis.analysis_id,
        sections: chosenSections,
      });

      if (response && response.tailoring_id) {
        setCurrentTailoring(response);
        setIsModalOpen(false);
        navigate(`/editor/${response.tailoring_id}`);
      }
    } catch (err) {
      setError(err.message || 'Failed to generate tailored resume suggestions.');
    } finally {
      setIsTailoringLoading(false);
    }
  };

  const data = currentAnalysis;

  return (
    <div className="max-w-6xl mx-auto space-y-8 py-6">
      {/* Header Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-200 pb-6">
        <div>
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-indigo-50 border border-indigo-100 text-indigo-700 text-xs font-semibold mb-2">
            <Sparkles className="w-3.5 h-3.5" /> Explainable ATS Scoring Engine
          </div>
          <h1 className="text-3xl font-extrabold text-slate-900">ATS Compatibility Dashboard</h1>
          <p className="text-slate-500 text-sm mt-1">
            Transparent breakdown of your resume against target job requirements.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <Button
            onClick={handleRunAnalysis}
            isLoading={loading}
            disabled={loading || !currentResume || !jobAnalysis}
            icon={RefreshCw}
            size="md"
          >
            {data ? 'Re-Run ATS Analysis' : 'Run ATS Analysis'}
          </Button>
        </div>
      </div>

      {error && (
        <Alert
          type="error"
          title="Analysis Error"
          message={error}
          onClose={() => setError(null)}
        />
      )}

      {/* Loading Progress State */}
      {loading && (
        <Card className="p-8 text-center space-y-4">
          <LoadingSpinner size="lg" label={PROGRESS_STEPS[stepIndex]} />
          <div className="max-w-md mx-auto space-y-2">
            <div className="w-full bg-slate-100 rounded-full h-2 overflow-hidden">
              <div
                className="bg-indigo-600 h-2 rounded-full transition-all duration-300"
                style={{ width: `${((stepIndex + 1) / PROGRESS_STEPS.length) * 100}%` }}
              ></div>
            </div>
            <p className="text-xs text-slate-400 font-medium">
              Step {stepIndex + 1} of {PROGRESS_STEPS.length}: {PROGRESS_STEPS[stepIndex]}...
            </p>
          </div>
        </Card>
      )}

      {/* Empty Prompt State if no analysis run yet */}
      {!data && !loading && (
        <Card className="p-10 text-center space-y-6">
          <div className="w-16 h-16 rounded-2xl bg-indigo-50 text-indigo-600 flex items-center justify-center mx-auto">
            <Award className="w-8 h-8" />
          </div>

          <div className="space-y-2 max-w-lg mx-auto">
            <h3 className="text-xl font-bold text-slate-900">Ready for ATS Matching</h3>
            <p className="text-sm text-slate-500">
              {currentResume && jobAnalysis
                ? 'Your resume and target job description are ready for hybrid ATS evaluation.'
                : 'Please make sure both a resume is parsed and a job description is analyzed before running ATS scoring.'}
            </p>
          </div>

          <div className="flex flex-wrap items-center justify-center gap-4">
            {!currentResume && (
              <Button onClick={() => navigate('/upload')} icon={FileText} variant="secondary">
                Upload & Parse Resume First
              </Button>
            )}
            {!jobAnalysis && (
              <Button onClick={() => navigate('/job-input')} icon={Briefcase} variant="secondary">
                Analyze Job Posting First
              </Button>
            )}
            {currentResume && jobAnalysis && (
              <Button onClick={handleRunAnalysis} icon={Sparkles} size="lg" className="px-8">
                Run ATS Analysis
              </Button>
            )}
          </div>
        </Card>
      )}

      {/* ATS Analysis Results Dashboard */}
      {data && !loading && (
        <div className="space-y-8">
          {/* Top Score Summary Card */}
          <div className="bg-white border border-slate-200 rounded-2xl p-6 sm:p-8 shadow-sm grid grid-cols-1 lg:grid-cols-3 gap-8 items-center">
            {/* Score Circle */}
            <div className="flex flex-col items-center justify-center border-b lg:border-b-0 lg:border-r border-slate-100 pb-6 lg:pb-0 lg:pr-8">
              <ScoreCircle score={data.overall_score} size={150} label="" />
              <div className="mt-3 text-center space-y-1">
                <Badge
                  variant={
                    data.overall_score >= 75
                      ? 'success'
                      : data.overall_score >= 60
                      ? 'primary'
                      : 'warning'
                  }
                  className="px-3 py-1 text-xs font-bold uppercase tracking-wider"
                >
                  {data.rating}
                </Badge>
                <p className="text-[11px] text-slate-400">Calculated by Deterministic Python Engine</p>
              </div>
            </div>

            {/* Score Meta Details */}
            <div className="lg:col-span-2 space-y-4">
              <div className="flex items-center justify-between">
                <div>
                  <h2 className="text-xl font-bold text-slate-900">Overall ATS Score Breakdown</h2>
                  <p className="text-xs text-slate-500">
                    Analysis ID: {data.analysis_id?.slice(0, 8)}... • Version {data.metadata?.scoring_version}
                  </p>
                </div>
              </div>

              {/* Disclaimer alert */}
              <div className="bg-slate-50 border border-slate-200 rounded-xl p-3.5 flex items-start gap-2.5 text-xs text-slate-600">
                <Info className="w-4 h-4 text-indigo-600 shrink-0 mt-0.5" />
                <p className="leading-relaxed">{data.disclaimer}</p>
              </div>
            </div>
          </div>

          {/* 8 Component Score Breakdown Bars */}
          <Card title="8-Part Component Score Breakdown" subtitle="Weighted contribution to final overall ATS score">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* Left Column Component Scores */}
              <div className="space-y-4">
                <div>
                  <div className="flex justify-between text-xs font-semibold text-slate-800 mb-1">
                    <span>Required Skills Match (35%)</span>
                    <span>{data.component_scores.required_skills}%</span>
                  </div>
                  <div className="w-full bg-slate-100 rounded-full h-2 overflow-hidden">
                    <div
                      className="bg-indigo-600 h-2 rounded-full transition-all duration-500"
                      style={{ width: `${data.component_scores.required_skills}%` }}
                    ></div>
                  </div>
                </div>

                <div>
                  <div className="flex justify-between text-xs font-semibold text-slate-800 mb-1">
                    <span>Important Keywords (20%)</span>
                    <span>{data.component_scores.keywords}%</span>
                  </div>
                  <div className="w-full bg-slate-100 rounded-full h-2 overflow-hidden">
                    <div
                      className="bg-blue-600 h-2 rounded-full transition-all duration-500"
                      style={{ width: `${data.component_scores.keywords}%` }}
                    ></div>
                  </div>
                </div>

                <div>
                  <div className="flex justify-between text-xs font-semibold text-slate-800 mb-1">
                    <span>Relevant Work Experience (15%)</span>
                    <span>{data.component_scores.experience}%</span>
                  </div>
                  <div className="w-full bg-slate-100 rounded-full h-2 overflow-hidden">
                    <div
                      className="bg-emerald-600 h-2 rounded-full transition-all duration-500"
                      style={{ width: `${data.component_scores.experience}%` }}
                    ></div>
                  </div>
                </div>

                <div>
                  <div className="flex justify-between text-xs font-semibold text-slate-800 mb-1">
                    <span>Relevant Projects (10%)</span>
                    <span>{data.component_scores.projects}%</span>
                  </div>
                  <div className="w-full bg-slate-100 rounded-full h-2 overflow-hidden">
                    <div
                      className="bg-sky-600 h-2 rounded-full transition-all duration-500"
                      style={{ width: `${data.component_scores.projects}%` }}
                    ></div>
                  </div>
                </div>
              </div>

              {/* Right Column Component Scores */}
              <div className="space-y-4">
                <div>
                  <div className="flex justify-between text-xs font-semibold text-slate-800 mb-1">
                    <span>Resume Structure (8%)</span>
                    <span>{data.component_scores.structure}%</span>
                  </div>
                  <div className="w-full bg-slate-100 rounded-full h-2 overflow-hidden">
                    <div
                      className="bg-purple-600 h-2 rounded-full transition-all duration-500"
                      style={{ width: `${data.component_scores.structure}%` }}
                    ></div>
                  </div>
                </div>

                <div>
                  <div className="flex justify-between text-xs font-semibold text-slate-800 mb-1">
                    <span>Education & Certifications (5%)</span>
                    <span>{data.component_scores.education_and_certifications}%</span>
                  </div>
                  <div className="w-full bg-slate-100 rounded-full h-2 overflow-hidden">
                    <div
                      className="bg-teal-600 h-2 rounded-full transition-all duration-500"
                      style={{ width: `${data.component_scores.education_and_certifications}%` }}
                    ></div>
                  </div>
                </div>

                <div>
                  <div className="flex justify-between text-xs font-semibold text-slate-800 mb-1">
                    <span>Action Verbs & Impact (4%)</span>
                    <span>{data.component_scores.action_verbs_and_impact}%</span>
                  </div>
                  <div className="w-full bg-slate-100 rounded-full h-2 overflow-hidden">
                    <div
                      className="bg-amber-500 h-2 rounded-full transition-all duration-500"
                      style={{ width: `${data.component_scores.action_verbs_and_impact}%` }}
                    ></div>
                  </div>
                </div>

                <div>
                  <div className="flex justify-between text-xs font-semibold text-slate-800 mb-1">
                    <span>Formatting & Readability (3%)</span>
                    <span>{data.component_scores.formatting_and_readability}%</span>
                  </div>
                  <div className="w-full bg-slate-100 rounded-full h-2 overflow-hidden">
                    <div
                      className="bg-slate-600 h-2 rounded-full transition-all duration-500"
                      style={{ width: `${data.component_scores.formatting_and_readability}%` }}
                    ></div>
                  </div>
                </div>
              </div>
            </div>
          </Card>

          {/* Priority Recommendations */}
          <Card title="Priority Improvements" subtitle="Truthful, actionable steps to boost your score">
            <div className="space-y-3">
              {data.priority_improvements && data.priority_improvements.length > 0 ? (
                data.priority_improvements.map((rec, idx) => (
                  <div key={idx} className="p-4 rounded-xl bg-amber-50/60 border border-amber-200/80 flex items-start gap-3">
                    <div className="w-6 h-6 rounded-full bg-amber-100 text-amber-700 flex items-center justify-center font-bold text-xs shrink-0 mt-0.5">
                      {idx + 1}
                    </div>
                    <p className="text-xs text-amber-900 leading-relaxed font-medium">{rec}</p>
                  </div>
                ))
              ) : (
                <p className="text-xs text-slate-400 italic">No major priority improvements flagged.</p>
              )}
            </div>
          </Card>

          {/* Skill Matching Analysis Tabs */}
          <Card title="Skills Matching Analysis" subtitle="Detailed evidence evaluation for required and preferred skills">
            {/* Tabs Header */}
            <div className="flex flex-wrap items-center gap-2 border-b border-slate-200 pb-3 mb-6">
              <button
                onClick={() => setActiveSkillTab('matched_required')}
                className={`px-3.5 py-2 rounded-lg text-xs font-semibold transition-colors ${
                  activeSkillTab === 'matched_required'
                    ? 'bg-indigo-600 text-white shadow-sm'
                    : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
                }`}
              >
                Matched Required ({data.skill_analysis?.matched_skills?.length || 0})
              </button>

              <button
                onClick={() => setActiveSkillTab('partially_matched')}
                className={`px-3.5 py-2 rounded-lg text-xs font-semibold transition-colors ${
                  activeSkillTab === 'partially_matched'
                    ? 'bg-indigo-600 text-white shadow-sm'
                    : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
                }`}
              >
                Partially Matched ({data.skill_analysis?.partially_matched_skills?.length || 0})
              </button>

              <button
                onClick={() => setActiveSkillTab('missing_required')}
                className={`px-3.5 py-2 rounded-lg text-xs font-semibold transition-colors ${
                  activeSkillTab === 'missing_required'
                    ? 'bg-rose-600 text-white shadow-sm'
                    : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
                }`}
              >
                Missing Required ({data.skill_analysis?.missing_required_skills?.length || 0})
              </button>

              <button
                onClick={() => setActiveSkillTab('preferred')}
                className={`px-3.5 py-2 rounded-lg text-xs font-semibold transition-colors ${
                  activeSkillTab === 'preferred'
                    ? 'bg-indigo-600 text-white shadow-sm'
                    : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
                }`}
              >
                Preferred Skills ({data.skill_analysis?.matched_preferred_skills?.length || 0})
              </button>
            </div>

            {/* Tab Content Display */}
            {activeSkillTab === 'matched_required' && (
              <div className="space-y-3">
                {data.skill_analysis?.matched_skills && data.skill_analysis.matched_skills.length > 0 ? (
                  data.skill_analysis.matched_skills.map((item, idx) => (
                    <div key={idx} className="p-4 bg-emerald-50/40 border border-emerald-200/80 rounded-xl space-y-2">
                      <div className="flex items-center justify-between">
                        <div className="flex items-center gap-2">
                          <CheckCircle2 className="w-4 h-4 text-emerald-600" />
                          <span className="font-bold text-sm text-slate-900">{item.job_skill}</span>
                        </div>
                        <div className="flex items-center gap-2">
                          <Badge variant="success" size="sm" className="uppercase">{item.match_type}</Badge>
                          {item.confidence < 1.0 && (
                            <span className="text-[11px] font-mono text-slate-500">Conf: {(item.confidence * 100).toFixed(0)}%</span>
                          )}
                        </div>
                      </div>
                      {item.evidence && item.evidence.length > 0 && (
                        <div className="bg-white p-2.5 rounded-lg border border-emerald-100 text-xs text-slate-700">
                          <span className="font-semibold text-slate-500 uppercase text-[10px]">Evidence ({item.evidence[0].section}):</span>
                          <p className="italic mt-0.5">"{item.evidence[0].text}"</p>
                        </div>
                      )}
                    </div>
                  ))
                ) : (
                  <p className="text-xs text-slate-400 italic">No matched required skills found.</p>
                )}
              </div>
            )}

            {activeSkillTab === 'partially_matched' && (
              <div className="space-y-3">
                {data.skill_analysis?.partially_matched_skills && data.skill_analysis.partially_matched_skills.length > 0 ? (
                  data.skill_analysis.partially_matched_skills.map((item, idx) => (
                    <div key={idx} className="p-4 bg-amber-50/40 border border-amber-200/80 rounded-xl space-y-2">
                      <div className="flex items-center justify-between">
                        <div className="flex items-center gap-2">
                          <AlertTriangle className="w-4 h-4 text-amber-600" />
                          <span className="font-bold text-sm text-slate-900">{item.job_skill}</span>
                        </div>
                        <Badge variant="warning" size="sm" className="uppercase">Partial (0.5)</Badge>
                      </div>
                      <p className="text-xs text-amber-900">{item.explanation}</p>
                    </div>
                  ))
                ) : (
                  <p className="text-xs text-slate-400 italic">No partially matched required skills.</p>
                )}
              </div>
            )}

            {activeSkillTab === 'missing_required' && (
              <div className="space-y-3">
                {data.skill_analysis?.missing_required_skills && data.skill_analysis.missing_required_skills.length > 0 ? (
                  data.skill_analysis.missing_required_skills.map((item, idx) => (
                    <div key={idx} className="p-4 bg-rose-50/40 border border-rose-200/80 rounded-xl space-y-2">
                      <div className="flex items-center justify-between">
                        <div className="flex items-center gap-2">
                          <XCircle className="w-4 h-4 text-rose-600" />
                          <span className="font-bold text-sm text-slate-900">{item.job_skill}</span>
                        </div>
                        <Badge variant="danger" size="sm" className="uppercase">Missing</Badge>
                      </div>
                      <p className="text-xs text-rose-900 leading-relaxed">
                        No direct or semantic evidence found in your resume. Add this skill only if you possess practical experience with it.
                      </p>
                    </div>
                  ))
                ) : (
                  <p className="text-xs text-slate-400 italic">All required skills were matched!</p>
                )}
              </div>
            )}

            {activeSkillTab === 'preferred' && (
              <div className="space-y-3">
                {data.skill_analysis?.matched_preferred_skills && data.skill_analysis.matched_preferred_skills.length > 0 ? (
                  data.skill_analysis.matched_preferred_skills.map((item, idx) => (
                    <div key={idx} className="p-3 bg-slate-50 border border-slate-200 rounded-xl flex items-center justify-between">
                      <span className="font-medium text-xs text-slate-800">{item.job_skill}</span>
                      <Badge variant="primary" size="sm">Matched Preferred</Badge>
                    </div>
                  ))
                ) : (
                  <p className="text-xs text-slate-400 italic">No preferred skills matched.</p>
                )}
              </div>
            )}
          </Card>

          {/* Keywords Analysis */}
          <Card title="Important Keywords Analysis" subtitle="Matched keywords vs missing ATS target terms">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <h4 className="text-xs font-bold uppercase tracking-wider text-emerald-700 mb-2 flex items-center gap-1.5">
                  <CheckCircle2 className="w-4 h-4 text-emerald-600" /> Matched Keywords ({data.keyword_analysis?.matched_keywords?.length || 0})
                </h4>
                <div className="flex flex-wrap gap-1.5">
                  {data.keyword_analysis?.matched_keywords?.map((kw, idx) => (
                    <Badge key={idx} variant="success" size="sm">{kw}</Badge>
                  )) || <span className="text-xs text-slate-400 italic">None matched</span>}
                </div>
              </div>

              <div>
                <h4 className="text-xs font-bold uppercase tracking-wider text-rose-700 mb-2 flex items-center gap-1.5">
                  <XCircle className="w-4 h-4 text-rose-600" /> Missing Keywords ({data.keyword_analysis?.missing_keywords?.length || 0})
                </h4>
                <div className="flex flex-wrap gap-1.5">
                  {data.keyword_analysis?.missing_keywords?.map((kw, idx) => (
                    <Badge key={idx} variant="danger" size="sm">{kw}</Badge>
                  )) || <span className="text-xs text-slate-400 italic">None missing</span>}
                </div>
              </div>
            </div>
          </Card>

          {/* Relevant Experience & Project Relevance Cards */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <Card title="Work Experience Alignment">
              {data.experience_analysis && data.experience_analysis.length > 0 ? (
                <div className="space-y-4">
                  {data.experience_analysis.map((exp, idx) => (
                    <div key={idx} className="p-4 bg-slate-50 rounded-xl border border-slate-200/80 space-y-2">
                      <div className="flex items-center justify-between">
                        <div>
                          <h5 className="text-sm font-bold text-slate-900">{exp.job_title}</h5>
                          <p className="text-xs text-slate-500">{exp.company}</p>
                        </div>
                        <Badge variant="primary" size="sm">{exp.relevance_score}% Relevance</Badge>
                      </div>
                      {exp.explanation && <p className="text-xs text-slate-600 leading-relaxed">{exp.explanation}</p>}
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-xs text-slate-400 italic">No work experience entries evaluated.</p>
              )}
            </Card>

            <Card title="Technical Project Alignment">
              {data.project_analysis && data.project_analysis.length > 0 ? (
                <div className="space-y-4">
                  {data.project_analysis.map((proj, idx) => (
                    <div key={idx} className="p-4 bg-slate-50 rounded-xl border border-slate-200/80 space-y-2">
                      <div className="flex items-center justify-between">
                        <h5 className="text-sm font-bold text-slate-900">{proj.project_name}</h5>
                        <Badge variant="info" size="sm">{proj.relevance_score}% Relevance</Badge>
                      </div>
                      {proj.explanation && <p className="text-xs text-slate-600 leading-relaxed">{proj.explanation}</p>}
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-xs text-slate-400 italic">No technical projects evaluated.</p>
              )}
            </Card>
          </div>

          {/* Bottom Tailor Resume Banner */}
          <div className="bg-gradient-to-r from-purple-900 via-indigo-900 to-slate-900 text-white rounded-3xl p-8 sm:p-10 shadow-2xl space-y-4 text-center sm:text-left flex flex-col sm:flex-row sm:items-center justify-between gap-6 border border-purple-500/20">
            <div className="space-y-2 max-w-xl">
              <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-purple-500/20 border border-purple-400/30 text-purple-200 text-xs font-semibold">
                <Sparkles className="w-3.5 h-3.5" /> Next Step: Phase 4 AI Tailoring
              </div>
              <h2 className="text-2xl font-extrabold text-white">Ready to optimize your resume?</h2>
              <p className="text-xs text-purple-200/80 leading-relaxed">
                Improve wording, reorder skills, and polish experience bullets without inventing any facts or unverified metrics.
              </p>
            </div>

            <Button
              onClick={() => setIsModalOpen(true)}
              icon={Sparkles}
              variant="primary"
              size="lg"
              className="bg-purple-600 hover:bg-purple-500 text-white px-8 py-4 shadow-xl shrink-0 text-sm font-extrabold"
            >
              ✨ Tailor Resume
            </Button>
          </div>
        </div>
      )}

      {/* Section Selection Modal */}
      <SectionSelector
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        onGenerate={handleGenerateTailoring}
        isLoading={isTailoringLoading}
      />
    </div>
  );
}

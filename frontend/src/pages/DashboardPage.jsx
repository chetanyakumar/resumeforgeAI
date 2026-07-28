import React from 'react';
import { Link } from 'react-router-dom';
import { Plus, FileText, Briefcase, Award, ArrowUpRight, Sparkles, CheckCircle2, User, Building2 } from 'lucide-react';
import Button from '../components/common/Button';
import Card from '../components/common/Card';
import Badge from '../components/common/Badge';
import { useApp } from '../context/AppContext';

export default function DashboardPage() {
  const { currentResume, parsedResume, jobAnalysis, recentResumes } = useApp();

  return (
    <div className="space-y-8 py-6 max-w-7xl mx-auto">
      {/* Header Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-200 pb-6">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900">Dashboard</h1>
          <p className="text-slate-500 text-sm mt-1">
            Overview of your uploaded resumes, structured JSON parsing, and job description analysis.
          </p>
        </div>
        <div className="flex items-center gap-3">
          <Link to="/upload">
            <Button icon={Plus} size="md">
              Upload Resume
            </Button>
          </Link>
          <Link to="/job-input">
            <Button variant="secondary" icon={Briefcase} size="md">
              Input Target Job
            </Button>
          </Link>
        </div>
      </div>

      {/* Metrics Summary Row */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm flex items-center gap-4">
          <div className="w-12 h-12 rounded-xl bg-indigo-50 text-indigo-600 flex items-center justify-center shrink-0">
            <FileText className="w-6 h-6" />
          </div>
          <div>
            <p className="text-xs font-medium text-slate-500">Uploaded Resumes</p>
            <p className="text-2xl font-bold text-slate-900">
              {recentResumes.length > 0 ? recentResumes.length : currentResume ? 1 : 0}
            </p>
          </div>
        </div>

        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm flex items-center gap-4">
          <div className="w-12 h-12 rounded-xl bg-blue-50 text-blue-600 flex items-center justify-center shrink-0">
            <Sparkles className="w-6 h-6" />
          </div>
          <div>
            <p className="text-xs font-medium text-slate-500">Structured Resume</p>
            <p className="text-sm font-semibold text-slate-900 mt-1">
              {parsedResume ? (
                <span className="text-emerald-600 font-bold flex items-center gap-1">
                  <CheckCircle2 className="w-4 h-4" /> Parsed JSON
                </span>
              ) : (
                <span className="text-slate-400">Not Parsed Yet</span>
              )}
            </p>
          </div>
        </div>

        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm flex items-center gap-4">
          <div className="w-12 h-12 rounded-xl bg-emerald-50 text-emerald-600 flex items-center justify-center shrink-0">
            <Briefcase className="w-6 h-6" />
          </div>
          <div>
            <p className="text-xs font-medium text-slate-500">Target Job Analysis</p>
            <p className="text-sm font-semibold text-slate-900 mt-1">
              {jobAnalysis ? (
                <span className="text-emerald-600 font-bold flex items-center gap-1">
                  <CheckCircle2 className="w-4 h-4" /> {jobAnalysis.job_title?.slice(0, 16)}...
                </span>
              ) : (
                <span className="text-slate-400">No Job Analyzed</span>
              )}
            </p>
          </div>
        </div>

        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm flex items-center gap-4">
          <div className="w-12 h-12 rounded-xl bg-amber-50 text-amber-600 flex items-center justify-center shrink-0">
            <Award className="w-6 h-6" />
          </div>
          <div>
            <p className="text-xs font-medium text-slate-500">ATS Matching Engine</p>
            <p className="text-xs font-semibold text-amber-700 bg-amber-50 px-2 py-0.5 rounded mt-1">
              Phase 3 Ready
            </p>
          </div>
        </div>
      </div>

      {/* Main Content Area */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Uploaded & Parsed Resume Summary */}
        <div className="lg:col-span-2 space-y-6">
          <Card title="Active Parsed Resume" subtitle="Extracted profile metadata and skill tags">
            {parsedResume ? (
              <div className="space-y-4">
                <div className="flex items-center justify-between p-3 bg-slate-50 rounded-lg border border-slate-100">
                  <div>
                    <h3 className="text-base font-bold text-slate-900">
                      {parsedResume.personal_information?.name || 'Candidate Profile'}
                    </h3>
                    <p className="text-xs text-slate-500">
                      {parsedResume.personal_information?.email || 'No email'} • {parsedResume.personal_information?.location || 'No location'}
                    </p>
                  </div>
                  <Link to="/upload">
                    <Button variant="outline" size="sm">View Full Resume</Button>
                  </Link>
                </div>

                <div>
                  <h4 className="text-xs font-semibold uppercase text-slate-400 mb-1.5">Parsed Technical Skills</h4>
                  <div className="flex flex-wrap gap-1.5">
                    {parsedResume.skills?.technical?.map((sk, idx) => (
                      <Badge key={idx} variant="primary" size="sm">{sk}</Badge>
                    )) || <span className="text-xs text-slate-400">None parsed</span>}
                  </div>
                </div>
              </div>
            ) : currentResume ? (
              <div className="p-4 bg-slate-50 rounded-xl border border-slate-100 flex items-center justify-between">
                <div>
                  <p className="text-sm font-semibold text-slate-900">{currentResume.original_filename}</p>
                  <p className="text-xs text-slate-500">Text extracted. Click to convert into structured JSON.</p>
                </div>
                <Link to="/upload">
                  <Button size="sm" icon={Sparkles}>Analyze Resume</Button>
                </Link>
              </div>
            ) : (
              <div className="text-center py-8 space-y-3">
                <FileText className="w-8 h-8 text-slate-400 mx-auto" />
                <p className="text-sm font-semibold text-slate-700">No active resume</p>
                <Link to="/upload">
                  <Button size="sm" icon={Plus}>Upload Resume</Button>
                </Link>
              </div>
            )}
          </Card>

          {/* Job Analysis Summary Card */}
          <Card title="Target Job Position Analysis" subtitle="Target role requirements & ATS keywords">
            {jobAnalysis ? (
              <div className="space-y-4">
                <div className="flex items-center justify-between p-3 bg-slate-50 rounded-lg border border-slate-100">
                  <div>
                    <h3 className="text-base font-bold text-slate-900">{jobAnalysis.job_title}</h3>
                    <p className="text-xs text-slate-500">{jobAnalysis.company_name || 'Company Not Specified'}</p>
                  </div>
                  <Link to="/job-input">
                    <Button variant="outline" size="sm">Edit Target Job</Button>
                  </Link>
                </div>

                <div>
                  <h4 className="text-xs font-semibold uppercase text-slate-400 mb-1.5">Required Skills</h4>
                  <div className="flex flex-wrap gap-1.5">
                    {jobAnalysis.required_skills?.map((sk, idx) => (
                      <Badge key={idx} variant="success" size="sm">{sk}</Badge>
                    ))}
                  </div>
                </div>
              </div>
            ) : (
              <div className="text-center py-8 space-y-3">
                <Briefcase className="w-8 h-8 text-slate-400 mx-auto" />
                <p className="text-sm font-semibold text-slate-700">No job description analyzed yet</p>
                <Link to="/job-input">
                  <Button size="sm" icon={Plus}>Analyze Job Description</Button>
                </Link>
              </div>
            )}
          </Card>
        </div>

        {/* Quick Navigation Cards */}
        <div className="space-y-6">
          <Card title="Workflow Steps">
            <div className="space-y-3">
              <Link to="/upload" className="block">
                <div className="p-3.5 rounded-xl border border-slate-200 hover:border-indigo-300 hover:bg-slate-50 transition-all flex items-center justify-between">
                  <div className="flex items-center gap-3">
                    <div className="w-8 h-8 rounded-lg bg-indigo-50 text-indigo-600 flex items-center justify-center font-bold text-xs">1</div>
                    <div>
                      <p className="text-sm font-semibold text-slate-900">Upload & Parse Resume</p>
                      <p className="text-xs text-slate-500">{parsedResume ? 'Completed' : 'Pending'}</p>
                    </div>
                  </div>
                  <ArrowUpRight className="w-4 h-4 text-slate-400" />
                </div>
              </Link>

              <Link to="/job-input" className="block">
                <div className="p-3.5 rounded-xl border border-slate-200 hover:border-indigo-300 hover:bg-slate-50 transition-all flex items-center justify-between">
                  <div className="flex items-center gap-3">
                    <div className="w-8 h-8 rounded-lg bg-indigo-50 text-indigo-600 flex items-center justify-center font-bold text-xs">2</div>
                    <div>
                      <p className="text-sm font-semibold text-slate-900">Job Description Input</p>
                      <p className="text-xs text-slate-500">{jobAnalysis ? 'Completed' : 'Pending'}</p>
                    </div>
                  </div>
                  <ArrowUpRight className="w-4 h-4 text-slate-400" />
                </div>
              </Link>
            </div>
          </Card>
        </div>
      </div>
    </div>
  );
}

import React from 'react';
import { Briefcase, Building2, CheckCircle2, Star, Wrench, FileText, MapPin, Clock, Tag, BookOpen, UserCheck } from 'lucide-react';
import Card from '../common/Card';
import Badge from '../common/Badge';

export default function JobAnalysisView({ data }) {
  if (!data) return null;

  const {
    job_title,
    company_name,
    required_skills = [],
    preferred_skills = [],
    tools_and_technologies = [],
    responsibilities = [],
    education_requirements = [],
    experience_requirements = [],
    soft_skills = [],
    important_keywords = [],
    employment_type,
    location,
  } = data;

  return (
    <div className="space-y-6">
      {/* Job Header */}
      <Card className="bg-white border-slate-200">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-100">
          <div>
            <div className="flex items-center gap-2">
              <span className="p-2 rounded-lg bg-indigo-50 text-indigo-600">
                <Briefcase className="w-5 h-5" />
              </span>
              <h2 className="text-xl font-bold text-slate-900">{job_title || 'Analyzed Job Position'}</h2>
            </div>
            <p className="text-xs text-slate-500 flex items-center gap-2 mt-1 pl-9">
              <span className="flex items-center gap-1"><Building2 className="w-3.5 h-3.5 text-slate-400" /> {company_name || 'Not Specified'}</span>
              {location && <span className="flex items-center gap-1"><MapPin className="w-3.5 h-3.5 text-slate-400" /> {location}</span>}
              {employment_type && <span className="flex items-center gap-1"><Clock className="w-3.5 h-3.5 text-slate-400" /> {employment_type}</span>}
            </p>
          </div>
          <Badge variant="primary" className="self-start sm:self-auto">Structured JD Analysis</Badge>
        </div>

        {/* Skills Summary Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-5 mt-4">
          <div>
            <h4 className="text-xs font-bold uppercase tracking-wider text-slate-700 mb-2 flex items-center gap-1.5">
              <CheckCircle2 className="w-4 h-4 text-emerald-600" /> Required Skills ({required_skills.length})
            </h4>
            <div className="flex flex-wrap gap-1.5">
              {required_skills.length > 0 ? (
                required_skills.map((sk, idx) => (
                  <Badge key={idx} variant="success">
                    {sk}
                  </Badge>
                ))
              ) : (
                <span className="text-xs text-slate-400 italic">None explicitly required</span>
              )}
            </div>
          </div>

          <div>
            <h4 className="text-xs font-bold uppercase tracking-wider text-slate-700 mb-2 flex items-center gap-1.5">
              <Star className="w-4 h-4 text-amber-500" /> Preferred Skills ({preferred_skills.length})
            </h4>
            <div className="flex flex-wrap gap-1.5">
              {preferred_skills.length > 0 ? (
                preferred_skills.map((sk, idx) => (
                  <Badge key={idx} variant="warning">
                    {sk}
                  </Badge>
                ))
              ) : (
                <span className="text-xs text-slate-400 italic">None specified</span>
              )}
            </div>
          </div>
        </div>
      </Card>

      {/* Tools, Technologies & Keywords */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        <Card title="Tools & Technologies" action={<Wrench className="w-4 h-4 text-indigo-600" />}>
          <div className="flex flex-wrap gap-1.5">
            {tools_and_technologies.length > 0 ? (
              tools_and_technologies.map((t, idx) => (
                <Badge key={idx} variant="primary">
                  {t}
                </Badge>
              ))
            ) : (
              <span className="text-xs text-slate-400 italic">None extracted</span>
            )}
          </div>
        </Card>

        <Card title="Important ATS Keywords" action={<Tag className="w-4 h-4 text-blue-600" />}>
          <div className="flex flex-wrap gap-1.5">
            {important_keywords.length > 0 ? (
              important_keywords.map((kw, idx) => (
                <Badge key={idx} variant="info">
                  {kw}
                </Badge>
              ))
            ) : (
              <span className="text-xs text-slate-400 italic">None extracted</span>
            )}
          </div>
        </Card>
      </div>

      {/* Responsibilities & Requirements */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        <Card title="Core Responsibilities" action={<FileText className="w-4 h-4 text-slate-600" />}>
          {responsibilities.length > 0 ? (
            <ul className="space-y-2 text-xs text-slate-700">
              {responsibilities.map((resp, idx) => (
                <li key={idx} className="flex items-start gap-2 p-2 rounded-lg bg-slate-50 border border-slate-100">
                  <span className="w-1.5 h-1.5 rounded-full bg-indigo-600 mt-1.5 shrink-0"></span>
                  <span className="leading-relaxed">{resp}</span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="text-xs text-slate-400 italic">No responsibilities extracted.</p>
          )}
        </Card>

        <div className="space-y-5">
          <Card title="Experience Requirements" action={<UserCheck className="w-4 h-4 text-slate-600" />}>
            {experience_requirements.length > 0 ? (
              <ul className="space-y-1.5 text-xs text-slate-700">
                {experience_requirements.map((exp, idx) => (
                  <li key={idx} className="p-2 rounded-lg bg-slate-50 border border-slate-100">
                    {exp}
                  </li>
                ))}
              </ul>
            ) : (
              <p className="text-xs text-slate-400 italic">None specified.</p>
            )}
          </Card>

          <Card title="Education Requirements" action={<BookOpen className="w-4 h-4 text-slate-600" />}>
            {education_requirements.length > 0 ? (
              <ul className="space-y-1.5 text-xs text-slate-700">
                {education_requirements.map((edu, idx) => (
                  <li key={idx} className="p-2 rounded-lg bg-slate-50 border border-slate-100">
                    {edu}
                  </li>
                ))}
              </ul>
            ) : (
              <p className="text-xs text-slate-400 italic">None specified.</p>
            )}
          </Card>
        </div>
      </div>
    </div>
  );
}

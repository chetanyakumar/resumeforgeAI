import React from 'react';
import { User, Briefcase, GraduationCap, Award, Code, Wrench, Heart, FolderGit2, CheckCircle2, MapPin, Mail, Phone, Linkedin, Github, Globe } from 'lucide-react';
import Card from '../common/Card';
import Badge from '../common/Badge';

export default function ParsedResumeView({ data }) {
  if (!data) return null;

  const {
    personal_information = {},
    professional_summary,
    skills = {},
    experience = [],
    projects = [],
    education = [],
    certifications = [],
    achievements = [],
  } = data;

  const renderValue = (val) => {
    if (!val || val.trim() === '') {
      return <span className="text-slate-400 italic text-xs">Not found</span>;
    }
    return val;
  };

  return (
    <div className="space-y-6">
      {/* Personal Information Header */}
      <Card className="bg-white border-slate-200">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-100">
          <div>
            <h2 className="text-xl font-bold text-slate-900">
              {renderValue(personal_information.name)}
            </h2>
            <p className="text-xs text-slate-500 flex items-center gap-1.5 mt-1">
              <MapPin className="w-3.5 h-3.5 text-slate-400" />
              {renderValue(personal_information.location)}
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-3 text-xs text-slate-600">
            {personal_information.email && (
              <span className="flex items-center gap-1 bg-slate-50 px-2.5 py-1 rounded-md border border-slate-200">
                <Mail className="w-3.5 h-3.5 text-indigo-500" /> {personal_information.email}
              </span>
            )}
            {personal_information.phone && (
              <span className="flex items-center gap-1 bg-slate-50 px-2.5 py-1 rounded-md border border-slate-200">
                <Phone className="w-3.5 h-3.5 text-indigo-500" /> {personal_information.phone}
              </span>
            )}
            {personal_information.linkedin && (
              <a
                href={personal_information.linkedin.startsWith('http') ? personal_information.linkedin : `https://${personal_information.linkedin}`}
                target="_blank"
                rel="noreferrer"
                className="flex items-center gap-1 bg-blue-50 text-blue-700 px-2.5 py-1 rounded-md border border-blue-200 hover:bg-blue-100 transition-colors"
              >
                <Linkedin className="w-3.5 h-3.5" /> LinkedIn
              </a>
            )}
            {personal_information.github && (
              <a
                href={personal_information.github.startsWith('http') ? personal_information.github : `https://${personal_information.github}`}
                target="_blank"
                rel="noreferrer"
                className="flex items-center gap-1 bg-slate-100 text-slate-800 px-2.5 py-1 rounded-md border border-slate-300 hover:bg-slate-200 transition-colors"
              >
                <Github className="w-3.5 h-3.5" /> GitHub
              </a>
            )}
          </div>
        </div>

        {/* Summary */}
        <div className="mt-4">
          <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1">
            Professional Summary
          </h4>
          <p className="text-sm text-slate-700 leading-relaxed">
            {renderValue(professional_summary)}
          </p>
        </div>
      </Card>

      {/* Skills Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
        <Card title="Technical Skills" action={<Code className="w-4 h-4 text-indigo-600" />}>
          <div className="flex flex-wrap gap-1.5">
            {skills.technical && skills.technical.length > 0 ? (
              skills.technical.map((sk, idx) => (
                <Badge key={idx} variant="primary">
                  {sk}
                </Badge>
              ))
            ) : (
              <span className="text-xs text-slate-400 italic">None listed</span>
            )}
          </div>
        </Card>

        <Card title="Tools & Platforms" action={<Wrench className="w-4 h-4 text-blue-600" />}>
          <div className="flex flex-wrap gap-1.5">
            {skills.tools && skills.tools.length > 0 ? (
              skills.tools.map((t, idx) => (
                <Badge key={idx} variant="info">
                  {t}
                </Badge>
              ))
            ) : (
              <span className="text-xs text-slate-400 italic">None listed</span>
            )}
          </div>
        </Card>

        <Card title="Soft Skills" action={<Heart className="w-4 h-4 text-emerald-600" />}>
          <div className="flex flex-wrap gap-1.5">
            {skills.soft_skills && skills.soft_skills.length > 0 ? (
              skills.soft_skills.map((s, idx) => (
                <Badge key={idx} variant="success">
                  {s}
                </Badge>
              ))
            ) : (
              <span className="text-xs text-slate-400 italic">None listed</span>
            )}
          </div>
        </Card>
      </div>

      {/* Work Experience */}
      <Card title="Work Experience" subtitle="Parsed employment history and bullet points">
        {experience && experience.length > 0 ? (
          <div className="space-y-6">
            {experience.map((exp, idx) => (
              <div key={idx} className="border-b border-slate-100 last:border-0 pb-5 last:pb-0 space-y-2">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-1">
                  <div>
                    <h4 className="text-base font-bold text-slate-900">{renderValue(exp.job_title)}</h4>
                    <p className="text-xs font-medium text-indigo-600">{renderValue(exp.company)}</p>
                  </div>
                  <span className="text-xs text-slate-400 font-medium bg-slate-50 px-2.5 py-1 rounded-md border border-slate-200">
                    {renderValue(exp.start_date)} - {renderValue(exp.end_date)}
                  </span>
                </div>

                {exp.bullets && exp.bullets.length > 0 && (
                  <ul className="list-disc list-inside space-y-1 text-xs text-slate-600 pl-1 leading-relaxed">
                    {exp.bullets.map((b, bIdx) => (
                      <li key={bIdx}>{b}</li>
                    ))}
                  </ul>
                )}
              </div>
            ))}
          </div>
        ) : (
          <p className="text-xs text-slate-400 italic">No work experience entries parsed.</p>
        )}
      </Card>

      {/* Projects */}
      {projects && projects.length > 0 && (
        <Card title="Projects">
          <div className="space-y-4">
            {projects.map((proj, idx) => (
              <div key={idx} className="p-4 bg-slate-50 rounded-xl border border-slate-200/60 space-y-2">
                <div className="flex items-center justify-between">
                  <h4 className="text-sm font-bold text-slate-900">{renderValue(proj.name)}</h4>
                  <div className="flex flex-wrap gap-1">
                    {proj.technologies?.map((tech, tIdx) => (
                      <Badge key={tIdx} size="sm" variant="default">
                        {tech}
                      </Badge>
                    ))}
                  </div>
                </div>
                {proj.description && <p className="text-xs text-slate-600">{proj.description}</p>}
                {proj.bullets && proj.bullets.length > 0 && (
                  <ul className="list-disc list-inside text-xs text-slate-600 space-y-0.5">
                    {proj.bullets.map((b, bIdx) => (
                      <li key={bIdx}>{b}</li>
                    ))}
                  </ul>
                )}
              </div>
            ))}
          </div>
        </Card>
      )}

      {/* Education & Certifications Row */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        <Card title="Education">
          {education && education.length > 0 ? (
            <div className="space-y-3">
              {education.map((edu, idx) => (
                <div key={idx} className="p-3 bg-slate-50 rounded-lg border border-slate-100">
                  <h5 className="text-sm font-bold text-slate-900">{renderValue(edu.degree)}</h5>
                  <p className="text-xs text-slate-600">{renderValue(edu.institution)}</p>
                  <p className="text-[11px] text-slate-400 mt-1">
                    {renderValue(edu.start_date)} - {renderValue(edu.end_date)}
                  </p>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-xs text-slate-400 italic">No education entries parsed.</p>
          )}
        </Card>

        <Card title="Certifications & Achievements">
          <div className="space-y-3">
            {certifications && certifications.length > 0 ? (
              certifications.map((cert, idx) => (
                <div key={idx} className="flex items-center justify-between text-xs p-2.5 bg-slate-50 rounded-lg">
                  <div>
                    <p className="font-semibold text-slate-800">{renderValue(cert.name)}</p>
                    <p className="text-slate-500">{renderValue(cert.issuer)}</p>
                  </div>
                  <span className="text-slate-400">{renderValue(cert.date)}</span>
                </div>
              ))
            ) : (
              <p className="text-xs text-slate-400 italic">No certifications parsed.</p>
            )}
          </div>
        </Card>
      </div>
    </div>
  );
}

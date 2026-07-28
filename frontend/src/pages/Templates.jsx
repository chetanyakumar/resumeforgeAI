import React from 'react';
import { useNavigate } from 'react-router-dom';
import { Layout, ArrowLeft, ShieldCheck, Sparkles } from 'lucide-react';
import Card from '../components/common/Card';
import Button from '../components/common/Button';
import TemplateCard from '../components/TemplateCard';
import { useApp } from '../context/AppContext';

export default function Templates() {
  const navigate = useNavigate();
  const { currentTailoring } = useApp();

  const TEMPLATES_LIST = [
    {
      key: 'modern',
      title: 'Modern ATS',
      description: 'Clean modern layout with purple accents, standard headings, and optimal section spacing.',
      features: ['A4 Standard', 'Purple Accent', '100% ATS Safe', 'Selectable Text'],
    },
    {
      key: 'minimal',
      title: 'Minimal',
      description: 'Ultra-clean monochrome typography designed for maximum content density and readability.',
      features: ['Monochrome', 'High Density', 'San-Serif', 'Compact'],
    },
    {
      key: 'professional',
      title: 'Professional',
      description: 'Classic executive layout featuring double header borders and serif typography.',
      features: ['Serif Heading', 'Executive Style', 'Corporate', 'Traditional'],
    },
    {
      key: 'ats',
      title: 'Ultra ATS',
      description: 'Strict, minimalist single-column format optimized for 100% parse rate across legacy ATS software.',
      features: ['Legacy ATS Compliant', 'Single Column', 'Zero Graphics', 'Universal Fonts'],
    },
    {
      key: 'faang',
      title: 'FAANG Tech',
      description: 'High-impact technical resume layout favored by tech giants (Google, Meta, Amazon).',
      features: ['Tech Stack Highlight', 'Inline Metrics', 'Single Page Focus', 'Monospace Code Tags'],
    },
  ];

  const handleSelectTemplate = (templateKey) => {
    if (currentTailoring?.tailoring_id) {
      navigate(`/preview/${currentTailoring.tailoring_id}?template=${templateKey}`);
    } else {
      navigate(`/upload`);
    }
  };

  return (
    <div className="max-w-6xl mx-auto py-6 space-y-8">
      <div className="flex items-center justify-between border-b border-slate-200 pb-6">
        <div>
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-purple-50 border border-purple-100 text-purple-700 text-xs font-semibold mb-2">
            <ShieldCheck className="w-3.5 h-3.5" /> 100% ATS Compatible Templates
          </div>
          <h1 className="text-3xl font-extrabold text-slate-900">ATS Resume Templates</h1>
          <p className="text-slate-500 text-sm mt-1">
            Choose from professionally crafted, parser-tested ATS resume designs.
          </p>
        </div>

        <Button onClick={() => navigate(-1)} icon={ArrowLeft} variant="secondary">
          Back
        </Button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {TEMPLATES_LIST.map((tpl) => (
          <TemplateCard
            key={tpl.key}
            templateKey={tpl.key}
            title={tpl.title}
            description={tpl.description}
            features={tpl.features}
            isSelected={false}
            onSelect={() => handleSelectTemplate(tpl.key)}
          />
        ))}
      </div>
    </div>
  );
}

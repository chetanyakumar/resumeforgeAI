import React from 'react';
import { Check, Sparkles, ShieldCheck } from 'lucide-react';
import Badge from './common/Badge';

export default function TemplateCard({ templateKey, title, description, features = [], isSelected, onSelect }) {
  return (
    <div
      onClick={onSelect}
      className={`rounded-2xl border p-5 cursor-pointer transition-all duration-200 bg-white space-y-4 shadow-sm hover:shadow-md ${
        isSelected
          ? 'border-purple-600 ring-2 ring-purple-200 bg-purple-50/10'
          : 'border-slate-200 hover:border-purple-300'
      }`}
    >
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <span className="font-extrabold text-sm text-slate-900 capitalize">{title}</span>
          <Badge variant="success" size="sm" className="flex items-center gap-1 text-[10px]">
            <ShieldCheck className="w-3 h-3" /> ATS Safe
          </Badge>
        </div>

        {isSelected && (
          <div className="w-6 h-6 rounded-full bg-purple-600 text-white flex items-center justify-center text-xs font-bold">
            <Check className="w-3.5 h-3.5" />
          </div>
        )}
      </div>

      <p className="text-xs text-slate-500 leading-relaxed font-sans">{description}</p>

      {features.length > 0 && (
        <div className="flex flex-wrap gap-1.5 pt-1">
          {features.map((feat, idx) => (
            <span key={idx} className="px-2 py-0.5 rounded-md bg-slate-100 text-slate-700 text-[11px] font-medium">
              {feat}
            </span>
          ))}
        </div>
      )}
    </div>
  );
}

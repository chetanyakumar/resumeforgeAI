import React from 'react';
import { Layers, ZoomIn, ZoomOut, Save, Printer, History, Layout } from 'lucide-react';
import Button from './common/Button';
import DownloadMenu from './DownloadMenu';

export default function Toolbar({
  activeTemplate = 'modern',
  onTemplateChange,
  zoomLevel = 100,
  onZoomIn,
  onZoomOut,
  onResetZoom,
  onDownloadPDF,
  onDownloadDOCX,
  onPrint,
  onSaveVersion,
  onViewHistory,
  isExporting = false,
  isSavingVersion = false,
}) {
  return (
    <div className="bg-white border border-slate-200 rounded-2xl p-3 sm:p-4 shadow-sm flex flex-wrap items-center justify-between gap-3 print:hidden">
      {/* Template Selector Dropdown */}
      <div className="flex items-center gap-2">
        <Layout className="w-4 h-4 text-purple-600 shrink-0" />
        <span className="text-xs font-bold text-slate-700 uppercase tracking-wider hidden sm:inline">
          Template:
        </span>
        <select
          value={activeTemplate}
          onChange={(e) => onTemplateChange(e.target.value)}
          className="px-3 py-1.5 rounded-xl border border-slate-200 text-xs font-semibold text-slate-800 bg-slate-50 focus:ring-2 focus:ring-purple-500 focus:outline-none capitalize"
        >
          <option value="modern">Modern ATS</option>
          <option value="minimal">Minimal</option>
          <option value="professional">Professional</option>
          <option value="ats">Ultra ATS</option>
          <option value="faang">FAANG Tech</option>
        </select>
      </div>

      {/* Zoom Controls */}
      <div className="flex items-center gap-1 bg-slate-100 p-1 rounded-xl">
        <button
          onClick={onZoomOut}
          title="Zoom Out"
          className="p-1.5 rounded-lg text-slate-600 hover:bg-white hover:text-slate-900 transition-colors"
        >
          <ZoomOut className="w-3.5 h-3.5" />
        </button>
        <span
          onClick={onResetZoom}
          title="Click to reset zoom"
          className="px-2 text-[11px] font-mono font-bold text-slate-700 cursor-pointer select-none"
        >
          {zoomLevel}%
        </span>
        <button
          onClick={onZoomIn}
          title="Zoom In"
          className="p-1.5 rounded-lg text-slate-600 hover:bg-white hover:text-slate-900 transition-colors"
        >
          <ZoomIn className="w-3.5 h-3.5" />
        </button>
      </div>

      {/* Actions: Save Version, Version History, Download */}
      <div className="flex items-center gap-2">
        <Button
          onClick={onSaveVersion}
          isLoading={isSavingVersion}
          disabled={isSavingVersion}
          variant="secondary"
          size="sm"
          icon={Save}
        >
          Save Snapshot
        </Button>

        <Button
          onClick={onViewHistory}
          variant="secondary"
          size="sm"
          icon={History}
        >
          History
        </Button>

        <DownloadMenu
          onDownloadPDF={onDownloadPDF}
          onDownloadDOCX={onDownloadDOCX}
          onPrint={onPrint}
          isExporting={isExporting}
        />
      </div>
    </div>
  );
}

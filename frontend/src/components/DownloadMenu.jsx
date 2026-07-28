import React, { useState, useRef, useEffect } from 'react';
import { Download, FileText, FileSpreadsheet, Printer, ChevronDown } from 'lucide-react';
import Button from './common/Button';

export default function DownloadMenu({ onDownloadPDF, onDownloadDOCX, onPrint, isExporting = false }) {
  const [open, setOpen] = useState(false);
  const menuRef = useRef(null);

  useEffect(() => {
    const handleClickOutside = (e) => {
      if (menuRef.current && !menuRef.current.contains(e.target)) {
        setOpen(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  return (
    <div className="relative inline-block text-left" ref={menuRef}>
      <Button
        onClick={() => setOpen(!open)}
        isLoading={isExporting}
        icon={Download}
        variant="primary"
        size="md"
        className="bg-purple-600 hover:bg-purple-700 text-white shadow-md flex items-center gap-1.5"
      >
        <span>Export / Download</span>
        <ChevronDown className="w-4 h-4" />
      </Button>

      {open && (
        <div className="origin-top-right absolute right-0 mt-2 w-52 rounded-2xl bg-white shadow-2xl border border-slate-100 ring-1 ring-black/5 z-50 p-1.5 space-y-1">
          <button
            onClick={() => {
              setOpen(false);
              onDownloadPDF();
            }}
            className="w-full text-left px-3.5 py-2.5 rounded-xl text-xs font-semibold text-slate-800 hover:bg-purple-50 hover:text-purple-700 flex items-center gap-2.5 transition-colors"
          >
            <FileText className="w-4 h-4 text-purple-600 shrink-0" />
            <div>
              <div className="font-bold">Export PDF</div>
              <div className="text-[10px] text-slate-400 font-normal">A4 ATS-Safe PDF</div>
            </div>
          </button>

          <button
            onClick={() => {
              setOpen(false);
              onDownloadDOCX();
            }}
            className="w-full text-left px-3.5 py-2.5 rounded-xl text-xs font-semibold text-slate-800 hover:bg-purple-50 hover:text-purple-700 flex items-center gap-2.5 transition-colors"
          >
            <FileSpreadsheet className="w-4 h-4 text-blue-600 shrink-0" />
            <div>
              <div className="font-bold">Export DOCX</div>
              <div className="text-[10px] text-slate-400 font-normal">Editable Word Document</div>
            </div>
          </button>

          <div className="border-t border-slate-100 my-1"></div>

          <button
            onClick={() => {
              setOpen(false);
              onPrint();
            }}
            className="w-full text-left px-3.5 py-2.5 rounded-xl text-xs font-semibold text-slate-800 hover:bg-slate-50 flex items-center gap-2.5 transition-colors"
          >
            <Printer className="w-4 h-4 text-slate-600 shrink-0" />
            <div>
              <div className="font-bold">Print Resume</div>
              <div className="text-[10px] text-slate-400 font-normal">Clean Browser Print</div>
            </div>
          </button>
        </div>
      )}
    </div>
  );
}

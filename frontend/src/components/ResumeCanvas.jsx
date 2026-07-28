import React from 'react';

export default function ResumeCanvas({ htmlContent = '', zoomLevel = 100 }) {
  const zoomScale = zoomLevel / 100;

  return (
    <div className="w-full overflow-x-auto flex justify-center py-4 bg-slate-100 rounded-3xl border border-slate-200 shadow-inner">
      <div
        className="bg-white text-slate-900 shadow-2xl rounded-sm transition-transform duration-150 origin-top border border-slate-300 print:shadow-none print:border-none print:w-full print:m-0"
        style={{
          width: '210mm',
          minHeight: '297mm',
          transform: `scale(${zoomScale})`,
          marginBottom: zoomLevel < 100 ? `-${(100 - zoomLevel) * 2.8}mm` : '0px',
        }}
      >
        <iframe
          title="Live Resume Canvas"
          srcDoc={htmlContent}
          className="w-full h-full border-none min-h-[297mm] rounded-sm print:h-auto"
          sandbox="allow-same-origin"
        />
      </div>
    </div>
  );
}

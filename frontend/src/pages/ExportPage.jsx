import React from 'react';
import Card from '../components/common/Card';
import Alert from '../components/common/Alert';

export default function ExportPage() {
  return (
    <div className="max-w-4xl mx-auto py-8 space-y-6">
      <div className="text-center space-y-2">
        <h1 className="text-3xl font-bold text-slate-900">PDF Resume Export</h1>
        <p className="text-slate-500 text-sm">Clean ATS-friendly PDF download step (Phase 5).</p>
      </div>
      <Card title="PDF Generator">
        <Alert
          type="info"
          title="Phase 5 Feature"
          message="ATS-friendly sanitized PDF export generator will be enabled in Phase 5."
        />
      </Card>
    </div>
  );
}

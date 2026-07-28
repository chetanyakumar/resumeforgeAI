import React, { useState, useEffect } from 'react';
import { useParams, useNavigate, useSearchParams } from 'react-router-dom';
import { ArrowLeft, Sparkles, AlertCircle, CheckCircle2 } from 'lucide-react';
import Card from '../components/common/Card';
import Button from '../components/common/Button';
import Alert from '../components/common/Alert';
import LoadingSpinner from '../components/common/LoadingSpinner';
import Toolbar from '../components/Toolbar';
import ResumeCanvas from '../components/ResumeCanvas';
import { TailoringService, ExportService, VersionService } from '../services/api';
import { useApp } from '../context/AppContext';

export default function ResumePreview() {
  const navigate = useNavigate();
  const { id: routeTailoringId } = useParams();
  const [searchParams] = useSearchParams();
  const initialTemplate = searchParams.get('template') || 'modern';

  const { finalTailoredResume, setFinalTailoredResume, currentAnalysis } = useApp();

  const [activeTemplate, setActiveTemplate] = useState(initialTemplate);
  const [zoomLevel, setZoomLevel] = useState(100);
  const [htmlContent, setHtmlContent] = useState('');
  
  const [loading, setLoading] = useState(false);
  const [exporting, setExporting] = useState(false);
  const [savingVersion, setSavingVersion] = useState(false);
  const [error, setError] = useState(null);
  const [successMsg, setSuccessMsg] = useState(null);

  // Load assembled resume JSON if not in context
  useEffect(() => {
    if (!finalTailoredResume && routeTailoringId && routeTailoringId !== 'snapshot') {
      fetchAssembledResume(routeTailoringId);
    }
  }, [routeTailoringId]);

  // Re-render HTML whenever template or finalTailoredResume changes
  useEffect(() => {
    if (finalTailoredResume) {
      renderLiveHtml(finalTailoredResume, activeTemplate);
    }
  }, [finalTailoredResume, activeTemplate]);

  const fetchAssembledResume = async (tailoringId) => {
    setLoading(true);
    setError(null);
    try {
      const data = await TailoringService.assembleResume(tailoringId);
      if (data) {
        setFinalTailoredResume(data);
      }
    } catch (err) {
      setError(err.message || 'Failed to assemble resume data.');
    } finally {
      setLoading(false);
    }
  };

  const renderLiveHtml = async (resumeData, template) => {
    try {
      const htmlStr = await ExportService.exportHTML({
        tailoring_id: routeTailoringId !== 'snapshot' ? routeTailoringId : undefined,
        resume_data: resumeData,
        template: template,
      });
      setHtmlContent(htmlStr);
    } catch (err) {
      setError('Failed to render template HTML.');
    }
  };

  const handleZoomIn = () => setZoomLevel((prev) => Math.min(prev + 15, 150));
  const handleZoomOut = () => setZoomLevel((prev) => Math.max(prev - 15, 60));
  const handleResetZoom = () => setZoomLevel(100);

  const handleDownloadPDF = async () => {
    setExporting(true);
    setError(null);
    try {
      const blob = await ExportService.exportPDF({
        tailoring_id: routeTailoringId !== 'snapshot' ? routeTailoringId : undefined,
        resume_data: finalTailoredResume,
        template: activeTemplate,
      });
      
      const url = window.URL.createObjectURL(new Blob([blob], { type: 'application/pdf' }));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `ResumeForge_${activeTemplate}.pdf`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);

      setSuccessMsg('PDF exported successfully!');
    } catch (err) {
      setError(err.message || 'PDF export failed.');
    } finally {
      setExporting(false);
    }
  };

  const handleDownloadDOCX = async () => {
    setExporting(true);
    setError(null);
    try {
      const blob = await ExportService.exportDOCX({
        tailoring_id: routeTailoringId !== 'snapshot' ? routeTailoringId : undefined,
        resume_data: finalTailoredResume,
        template: activeTemplate,
      });

      const url = window.URL.createObjectURL(new Blob([blob]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `ResumeForge_${activeTemplate}.docx`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);

      setSuccessMsg('Editable DOCX exported successfully!');
    } catch (err) {
      setError(err.message || 'DOCX export failed.');
    } finally {
      setExporting(false);
    }
  };

  const handlePrint = () => {
    window.print();
  };

  const handleSaveVersion = async () => {
    setSavingVersion(true);
    setError(null);
    try {
      const snapshot = await VersionService.createVersion({
        tailoring_id: routeTailoringId !== 'snapshot' ? routeTailoringId : undefined,
        resume_data: finalTailoredResume,
        template: activeTemplate,
        ats_score: currentAnalysis?.overall_score,
        notes: `Snapshot saved with ${activeTemplate} template`,
      });

      setSuccessMsg(`Saved Version v${snapshot.version_number} successfully!`);
    } catch (err) {
      setError(err.message || 'Failed to save version snapshot.');
    } finally {
      setSavingVersion(false);
    }
  };

  if (loading && !finalTailoredResume) {
    return (
      <Card className="p-12 text-center my-12">
        <LoadingSpinner size="lg" label="Rendering live resume canvas..." />
      </Card>
    );
  }

  return (
    <div className="max-w-6xl mx-auto space-y-6 py-6">
      {/* Header Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-200 pb-4 print:hidden">
        <div>
          <h1 className="text-3xl font-extrabold text-slate-900">Live Resume Builder & Export</h1>
          <p className="text-slate-500 text-sm mt-1">
            Preview ATS templates live, switch designs, and export high-quality PDF/DOCX.
          </p>
        </div>

        <Button onClick={() => navigate(-1)} icon={ArrowLeft} variant="secondary">
          Back
        </Button>
      </div>

      {error && (
        <Alert
          type="error"
          title="Export Engine Error"
          message={error}
          onClose={() => setError(null)}
        />
      )}

      {successMsg && (
        <Alert
          type="success"
          title="Action Successful"
          message={successMsg}
          onClose={() => setSuccessMsg(null)}
        />
      )}

      {/* Sticky Control Toolbar */}
      <Toolbar
        activeTemplate={activeTemplate}
        onTemplateChange={setActiveTemplate}
        zoomLevel={zoomLevel}
        onZoomIn={handleZoomIn}
        onZoomOut={handleZoomOut}
        onResetZoom={handleResetZoom}
        onDownloadPDF={handleDownloadPDF}
        onDownloadDOCX={handleDownloadDOCX}
        onPrint={handlePrint}
        onSaveVersion={handleSaveVersion}
        onViewHistory={() => navigate('/versions')}
        isExporting={exporting}
        isSavingVersion={savingVersion}
      />

      {/* Live Resume Canvas */}
      <ResumeCanvas htmlContent={htmlContent} zoomLevel={zoomLevel} />
    </div>
  );
}

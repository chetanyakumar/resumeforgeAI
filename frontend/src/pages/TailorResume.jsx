import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Sparkles, ArrowRight } from 'lucide-react';
import Card from '../components/common/Card';
import Button from '../components/common/Button';
import SectionSelector from '../components/SectionSelector';
import Alert from '../components/common/Alert';
import { TailoringService } from '../services/api';
import { useApp } from '../context/AppContext';

export default function TailorResume() {
  const navigate = useNavigate();
  const { currentAnalysis, setCurrentTailoring } = useApp();
  const [modalOpen, setModalOpen] = useState(true);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleGenerate = async (chosenSections) => {
    if (!currentAnalysis?.analysis_id) {
      setError('No active ATS Analysis found. Please run ATS analysis from the dashboard first.');
      return;
    }

    setLoading(true);
    setError(null);
    try {
      const response = await TailoringService.createTailoring({
        analysis_id: currentAnalysis.analysis_id,
        sections: chosenSections,
      });

      if (response && response.tailoring_id) {
        setCurrentTailoring(response);
        navigate(`/editor/${response.tailoring_id}`);
      }
    } catch (err) {
      setError(err.message || 'Failed to create tailoring session.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto py-8 space-y-6">
      <div className="text-center space-y-2">
        <h1 className="text-3xl font-extrabold text-slate-900">AI Resume Tailoring Engine</h1>
        <p className="text-slate-500 text-sm">Optimize resume sections strictly using verified facts.</p>
      </div>

      {error && (
        <Alert
          type="error"
          title="Tailoring Launch Error"
          message={error}
          onClose={() => setError(null)}
        />
      )}

      <Card className="p-8 text-center space-y-6">
        <div className="w-16 h-16 rounded-3xl bg-purple-100 text-purple-700 flex items-center justify-center mx-auto">
          <Sparkles className="w-8 h-8" />
        </div>
        <div className="space-y-2 max-w-md mx-auto">
          <h3 className="text-xl font-bold text-slate-900">Launch Tailoring Process</h3>
          <p className="text-xs text-slate-500">
            Select sections to rewrite with AI. Zero fake skills or metrics will be generated.
          </p>
        </div>

        <Button
          onClick={() => setModalOpen(true)}
          icon={Sparkles}
          variant="primary"
          size="lg"
          className="bg-purple-600 hover:bg-purple-700 text-white px-8"
        >
          Select Sections & Tailor
        </Button>
      </Card>

      <SectionSelector
        isOpen={modalOpen}
        onClose={() => setModalOpen(false)}
        onGenerate={handleGenerate}
        isLoading={loading}
      />
    </div>
  );
}

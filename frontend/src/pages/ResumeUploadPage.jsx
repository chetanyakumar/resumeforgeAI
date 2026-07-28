import React, { useState, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { Upload, FileText, CheckCircle2, AlertCircle, ArrowRight, Eye, RefreshCw, Sparkles, Layers } from 'lucide-react';
import Button from '../components/common/Button';
import Card from '../components/common/Card';
import Alert from '../components/common/Alert';
import Badge from '../components/common/Badge';
import LoadingSpinner from '../components/common/LoadingSpinner';
import ParsedResumeView from '../components/resume/ParsedResumeView';
import { ResumeService } from '../services/api';
import { useApp } from '../context/AppContext';

export default function ResumeUploadPage() {
  const navigate = useNavigate();
  const { currentResume, setCurrentResume, parsedResume, setParsedResume } = useApp();

  const [file, setFile] = useState(null);
  const [dragActive, setDragActive] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [parsing, setParsing] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [error, setError] = useState(null);
  const [parsedData, setParsedData] = useState(currentResume);
  const [showRawText, setShowRawText] = useState(false);
  const [showStructuredView, setShowStructuredView] = useState(!!parsedResume);

  const fileInputRef = useRef(null);

  const MAX_SIZE_MB = 10;
  const ALLOWED_TYPES = ['.pdf', '.docx'];

  const validateFile = (selectedFile) => {
    setError(null);
    if (!selectedFile) return false;

    const extension = '.' + selectedFile.name.split('.').pop().toLowerCase();
    if (!ALLOWED_TYPES.includes(extension)) {
      setError(`Invalid file format "${extension}". Only PDF (.pdf) and Word (.docx) files are supported.`);
      return false;
    }

    const sizeMb = selectedFile.size / (1024 * 1024);
    if (sizeMb > MAX_SIZE_MB) {
      setError(`File size (${sizeMb.toFixed(2)} MB) exceeds the maximum allowed limit of ${MAX_SIZE_MB} MB.`);
      return false;
    }

    return true;
  };

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      const selected = e.target.files[0];
      if (validateFile(selected)) {
        setFile(selected);
        setParsedData(null);
      }
    }
  };

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const selected = e.dataTransfer.files[0];
      if (validateFile(selected)) {
        setFile(selected);
        setParsedData(null);
      }
    }
  };

  const handleUpload = async () => {
    if (!file) return;

    setUploading(true);
    setUploadProgress(0);
    setError(null);

    try {
      const response = await ResumeService.uploadResume(file, (progress) => {
        setUploadProgress(progress);
      });

      if (response && response.success) {
        setParsedData(response);
        setCurrentResume(response);
      }
    } catch (err) {
      setError(err.message || 'Failed to upload and process resume. Please try again.');
    } finally {
      setUploading(false);
    }
  };

  const handleParseResume = async () => {
    const resumeId = parsedData?.resume_id || currentResume?.resume_id;
    if (!resumeId) return;

    setParsing(true);
    setError(null);

    try {
      const response = await ResumeService.parseResume(resumeId);
      if (response && response.parsed_resume) {
        setParsedResume(response.parsed_resume);
        setShowStructuredView(true);
      }
    } catch (err) {
      setError(err.message || 'Structured LLM resume parsing failed. Please try again.');
    } finally {
      setParsing(false);
    }
  };

  const handleReset = () => {
    setFile(null);
    setParsedData(null);
    setParsedResume(null);
    setError(null);
    setUploadProgress(0);
    setShowStructuredView(false);
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-8 py-6">
      {/* Header */}
      <div className="text-center space-y-2">
        <h1 className="text-3xl font-extrabold text-slate-900">Upload & Parse Resume</h1>
        <p className="text-slate-500 text-sm max-w-xl mx-auto">
          Upload your PDF or DOCX resume. Extract raw text instantly and parse into structured JSON using AI.
        </p>
      </div>

      {error && (
        <Alert
          type="error"
          title="Operation Error"
          message={error}
          onClose={() => setError(null)}
        />
      )}

      {/* Main Upload Card */}
      {!parsedData ? (
        <Card className="p-8">
          <div
            onDragEnter={handleDrag}
            onDragLeave={handleDrag}
            onDragOver={handleDrag}
            onDrop={handleDrop}
            onClick={() => fileInputRef.current?.click()}
            className={`border-2 border-dashed rounded-2xl p-10 text-center transition-all cursor-pointer ${
              dragActive
                ? 'border-indigo-600 bg-indigo-50/50 scale-[0.99]'
                : file
                ? 'border-emerald-400 bg-emerald-50/30'
                : 'border-slate-300 hover:border-indigo-400 hover:bg-slate-50/50'
            }`}
          >
            <input
              ref={fileInputRef}
              type="file"
              accept=".pdf,.docx"
              onChange={handleFileChange}
              className="hidden"
            />

            <div className="flex flex-col items-center gap-3">
              <div
                className={`w-16 h-16 rounded-2xl flex items-center justify-center transition-colors ${
                  file
                    ? 'bg-emerald-100 text-emerald-600'
                    : 'bg-indigo-50 text-indigo-600'
                }`}
              >
                {file ? <FileText className="w-8 h-8" /> : <Upload className="w-8 h-8" />}
              </div>

              {file ? (
                <div className="space-y-1">
                  <p className="font-semibold text-slate-900 text-base">{file.name}</p>
                  <p className="text-xs text-slate-500">
                    {(file.size / (1024 * 1024)).toFixed(2)} MB • Click or drag to change
                  </p>
                </div>
              ) : (
                <div className="space-y-1">
                  <p className="font-semibold text-slate-800 text-base">
                    Drag & drop your resume here, or{' '}
                    <span className="text-indigo-600 underline underline-offset-2">browse file</span>
                  </p>
                  <p className="text-xs text-slate-400">
                    Supports PDF and DOCX (Max {MAX_SIZE_MB}MB)
                  </p>
                </div>
              )}
            </div>
          </div>

          {/* Upload Progress */}
          {uploading && (
            <div className="mt-6 space-y-2">
              <div className="flex items-center justify-between text-xs font-medium text-slate-600">
                <span>Extracting document text...</span>
                <span>{uploadProgress}%</span>
              </div>
              <div className="w-full bg-slate-100 rounded-full h-2 overflow-hidden">
                <div
                  className="bg-indigo-600 h-2 rounded-full transition-all duration-300"
                  style={{ width: `${uploadProgress}%` }}
                ></div>
              </div>
            </div>
          )}

          {/* Action Buttons */}
          <div className="mt-8 flex items-center justify-end gap-3">
            {file && (
              <Button variant="ghost" onClick={handleReset} disabled={uploading}>
                Reset
              </Button>
            )}
            <Button
              onClick={handleUpload}
              disabled={!file || uploading}
              isLoading={uploading}
              icon={Upload}
              className="px-6"
            >
              Upload & Extract Text
            </Button>
          </div>
        </Card>
      ) : (
        /* Parsed Result Success State */
        <div className="space-y-6">
          <Alert
            type="success"
            title="Resume Uploaded & Saved!"
            message="Your resume text is ready. Click 'Analyze Resume' to parse into structured skills, experience, and education."
          />

          <Card title="Document Summary & Metadata">
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mb-6">
              <div className="bg-slate-50 p-4 rounded-xl border border-slate-100">
                <p className="text-xs text-slate-500 font-medium">Format</p>
                <p className="text-lg font-bold text-slate-900 uppercase">
                  {parsedData.file_type}
                </p>
              </div>

              <div className="bg-slate-50 p-4 rounded-xl border border-slate-100">
                <p className="text-xs text-slate-500 font-medium">Word Count</p>
                <p className="text-lg font-bold text-slate-900">
                  {parsedData.extracted_data?.word_count?.toLocaleString() || 0}
                </p>
              </div>

              <div className="bg-slate-50 p-4 rounded-xl border border-slate-100">
                <p className="text-xs text-slate-500 font-medium">Characters</p>
                <p className="text-lg font-bold text-slate-900">
                  {parsedData.extracted_data?.char_count?.toLocaleString() || 0}
                </p>
              </div>

              <div className="bg-slate-50 p-4 rounded-xl border border-slate-100">
                <p className="text-xs text-slate-500 font-medium">Pages</p>
                <p className="text-lg font-bold text-slate-900">
                  {parsedData.extracted_data?.page_count || 1}
                </p>
              </div>
            </div>

            <div className="flex flex-wrap items-center justify-between gap-3 border-t border-slate-100 pt-4">
              <div className="flex items-center gap-2">
                <Badge variant="primary">{parsedData.original_filename}</Badge>
                <span className="text-xs text-slate-400">ID: {parsedData.resume_id?.slice(0, 8)}...</span>
              </div>

              <div className="flex items-center gap-2">
                <Button
                  variant="outline"
                  size="sm"
                  icon={Eye}
                  onClick={() => setShowRawText(!showRawText)}
                >
                  {showRawText ? 'Hide Raw Text' : 'Raw Text'}
                </Button>

                <Button
                  variant="primary"
                  size="sm"
                  icon={Sparkles}
                  onClick={handleParseResume}
                  isLoading={parsing}
                  disabled={parsing}
                >
                  Analyze Resume
                </Button>
              </div>
            </div>

            {showRawText && (
              <div className="mt-4 p-4 bg-slate-900 text-slate-100 rounded-xl text-xs font-mono max-h-64 overflow-y-auto whitespace-pre-wrap leading-relaxed custom-scrollbar">
                {parsedData.extracted_data?.raw_text}
              </div>
            )}
          </Card>

          {/* Structured JSON Parsing Display */}
          {parsing && (
            <LoadingSpinner label="AI Agent parsing resume into structured JSON..." size="lg" />
          )}

          {parsedResume && showStructuredView && !parsing && (
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <h3 className="text-lg font-bold text-slate-900 flex items-center gap-2">
                  <Sparkles className="w-5 h-5 text-indigo-600" /> Structured Resume JSON
                </h3>
                <Badge variant="success">Parsed Successfully</Badge>
              </div>
              <ParsedResumeView data={parsedResume} />
            </div>
          )}

          <div className="flex items-center justify-between pt-4">
            <Button variant="secondary" icon={RefreshCw} onClick={handleReset}>
              Upload Another Resume
            </Button>
            <Button
              icon={ArrowRight}
              onClick={() => navigate('/job-input')}
              className="px-6"
            >
              Proceed to Job Analysis
            </Button>
          </div>
        </div>
      )}
    </div>
  );
}

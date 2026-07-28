import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { AppProvider } from './context/AppContext';
import Navbar from './components/layout/Navbar';
import Footer from './components/layout/Footer';
import LandingPage from './pages/LandingPage';
import DashboardPage from './pages/DashboardPage';
import ResumeUploadPage from './pages/ResumeUploadPage';
import JobInputPage from './pages/JobInputPage';
import AnalysisResultsPage from './pages/AnalysisResultsPage';
import ComparisonEditorPage from './pages/ComparisonEditorPage';
import TailorResume from './pages/TailorResume';
import ResumePreview from './pages/ResumePreview';
import Templates from './pages/Templates';
import VersionHistory from './pages/VersionHistory';
import ExportPage from './pages/ExportPage';

export default function App() {
  return (
    <AppProvider>
      <Router>
        <div className="flex flex-col min-h-screen bg-slate-50 text-slate-900 font-sans">
          <Navbar />
          <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-6">
            <Routes>
              <Route path="/" element={<LandingPage />} />
              <Route path="/dashboard" element={<DashboardPage />} />
              <Route path="/upload" element={<ResumeUploadPage />} />
              <Route path="/job-input" element={<JobInputPage />} />
              <Route path="/analysis/:id" element={<AnalysisResultsPage />} />
              <Route path="/tailor" element={<TailorResume />} />
              <Route path="/editor/:id" element={<ComparisonEditorPage />} />
              <Route path="/preview/:id" element={<ResumePreview />} />
              <Route path="/templates" element={<Templates />} />
              <Route path="/versions" element={<VersionHistory />} />
              <Route path="/export/:id" element={<ExportPage />} />
            </Routes>
          </main>
          <Footer />
        </div>
      </Router>
    </AppProvider>
  );
}

import React, { createContext, useContext, useState, useEffect } from 'react';

const AppContext = createContext();

export function AppProvider({ children }) {
  const [currentResume, setCurrentResume] = useState(() => {
    const saved = localStorage.getItem('resumeforge_meta_resume');
    return saved ? JSON.parse(saved) : null;
  });

  const [parsedResume, setParsedResume] = useState(() => {
    const saved = localStorage.getItem('resumeforge_parsed_resume');
    return saved ? JSON.parse(saved) : null;
  });

  const [jobAnalysis, setJobAnalysis] = useState(() => {
    const saved = localStorage.getItem('resumeforge_job_analysis');
    return saved ? JSON.parse(saved) : null;
  });

  const [currentAnalysis, setCurrentAnalysis] = useState(() => {
    const saved = localStorage.getItem('resumeforge_current_analysis');
    return saved ? JSON.parse(saved) : null;
  });

  const [recentResumes, setRecentResumes] = useState([]);

  useEffect(() => {
    if (currentResume) {
      const safeMeta = {
        resume_id: currentResume.resume_id,
        original_filename: currentResume.original_filename,
        file_type: currentResume.file_type,
        file_size_bytes: currentResume.file_size_bytes,
        extracted_data: currentResume.extracted_data ? {
          word_count: currentResume.extracted_data.word_count,
          char_count: currentResume.extracted_data.char_count,
          page_count: currentResume.extracted_data.page_count,
          file_type: currentResume.extracted_data.file_type,
        } : null,
      };
      localStorage.setItem('resumeforge_meta_resume', JSON.stringify(safeMeta));
    }
  }, [currentResume]);

  useEffect(() => {
    if (parsedResume) {
      localStorage.setItem('resumeforge_parsed_resume', JSON.stringify(parsedResume));
    }
  }, [parsedResume]);

  useEffect(() => {
    if (jobAnalysis) {
      localStorage.setItem('resumeforge_job_analysis', JSON.stringify(jobAnalysis));
    }
  }, [jobAnalysis]);

  useEffect(() => {
    if (currentAnalysis) {
      localStorage.setItem('resumeforge_current_analysis', JSON.stringify(currentAnalysis));
    }
  }, [currentAnalysis]);

  const addResume = (resumeData) => {
    setCurrentResume(resumeData);
    if (resumeData?.parsed_resume) {
      setParsedResume(resumeData.parsed_resume);
    }
    setRecentResumes((prev) => [
      resumeData,
      ...prev.filter((r) => r.resume_id !== resumeData.resume_id),
    ]);
  };

  const updateJobAnalysis = (analysisData) => {
    setJobAnalysis(analysisData);
  };

  const [currentTailoring, setCurrentTailoring] = useState(null);
  const [finalTailoredResume, setFinalTailoredResume] = useState(null);

  const clearAllState = () => {
    setCurrentResume(null);
    setParsedResume(null);
    setJobAnalysis(null);
    setCurrentAnalysis(null);
    setCurrentTailoring(null);
    setFinalTailoredResume(null);
    localStorage.removeItem('resumeforge_meta_resume');
    localStorage.removeItem('resumeforge_parsed_resume');
    localStorage.removeItem('resumeforge_job_analysis');
    localStorage.removeItem('resumeforge_current_analysis');
  };

  return (
    <AppContext.Provider
      value={{
        currentResume,
        setCurrentResume: addResume,
        parsedResume,
        setParsedResume,
        jobAnalysis,
        setJobAnalysis: updateJobAnalysis,
        currentAnalysis,
        setCurrentAnalysis,
        currentTailoring,
        setCurrentTailoring,
        finalTailoredResume,
        setFinalTailoredResume,
        recentResumes,
        clearAllState,
      }}
    >
      {children}
    </AppContext.Provider>
  );
}

export function useApp() {
  const context = useContext(AppContext);
  if (!context) {
    throw new Error('useApp must be used within an AppProvider');
  }
  return context;
}

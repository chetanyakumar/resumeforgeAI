import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 1800000,
});

api.interceptors.response.use(
  (response) => response.data,
  (error) => {
    let errorMessage = 'An unexpected error occurred. Please try again.';
    if (error.response?.data?.error) {
      errorMessage = error.response.data.error;
    } else if (error.response?.data?.detail) {
      errorMessage = typeof error.response.data.detail === 'string'
        ? error.response.data.detail
        : JSON.stringify(error.response.data.detail);
    } else if (error.message) {
      errorMessage = error.message;
    }
    return Promise.reject(new Error(errorMessage));
  }
);

export const HealthService = {
  getHealth: () => api.get('/health'),
};

export const ResumeService = {
  uploadResume: (file, onUploadProgress) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post('/resumes/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      onUploadProgress: (progressEvent) => {
        if (onUploadProgress && progressEvent.total) {
          const percentCompleted = Math.round(
            (progressEvent.loaded * 100) / progressEvent.total
          );
          onUploadProgress(percentCompleted);
        }
      },
    });
  },
  getResume: (resumeId) => api.get(`/resumes/${resumeId}`),
  parseResume: (resumeId) => api.post(`/resumes/${resumeId}/parse`),
};

export const JobService = {
  analyzeJobDescription: (payload) => api.post('/jobs/analyze', payload),
  getJobAnalysis: (jobId) => api.get(`/jobs/${jobId}`),
};

export const AnalysisService = {
  createAnalysis: (payload) => api.post('/analysis', payload),
  getAnalysis: (analysisId) => api.get(`/analysis/${analysisId}`),
};

export const TailoringService = {
  createTailoring: (payload) => api.post('/tailoring', payload),
  getTailoring: (id) => api.get(`/tailoring/${id}`),
  updateChange: (id, changeId, payload) => api.put(`/tailoring/${id}/changes/${changeId}`, payload),
  assembleResume: (id, payload) => api.post(`/tailoring/${id}/assemble`, payload),
};

export const ExportService = {
  exportPDF: (payload) => api.post('/export/pdf', payload, { responseType: 'blob' }),
  exportDOCX: (payload) => api.post('/export/docx', payload, { responseType: 'blob' }),
  exportHTML: (payload) => api.post('/export/html', payload, { responseType: 'text' }),
};

export const VersionService = {
  createVersion: (payload) => api.post('/versions', payload),
  listVersions: () => api.get('/versions'),
  getVersion: (id) => api.get(`/versions/${id}`),
  compareVersions: (payload) => api.post('/versions/compare', payload),
};

export default api;

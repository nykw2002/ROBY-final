/**
 * API client for communicating with the backend
 */
import axios from 'axios';
import { Template, TemplateCreate, ProcessResponse } from './types';

const BACKEND_URL = process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: BACKEND_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const templateApi = {
  // Create a new template
  create: async (data: TemplateCreate): Promise<Template> => {
    const response = await api.post('/api/templates', data);
    return response.data;
  },

  // Get all templates
  getAll: async (): Promise<Template[]> => {
    const response = await api.get('/api/templates');
    return response.data;
  },

  // Get a specific template
  get: async (id: string): Promise<Template> => {
    const response = await api.get(`/api/templates/${id}`);
    return response.data;
  },

  // Update a template
  update: async (id: string, data: TemplateCreate): Promise<Template> => {
    const response = await api.put(`/api/templates/${id}`, data);
    return response.data;
  },

  // Delete a template
  delete: async (id: string): Promise<void> => {
    await api.delete(`/api/templates/${id}`);
  },
};

export const processingApi = {
  // Process files with a template
  processFiles: async (templateId: string, files: File[]): Promise<ProcessResponse> => {
    const formData = new FormData();
    formData.append('template_id', templateId);

    files.forEach((file) => {
      formData.append('files', file);
    });

    const response = await api.post('/api/process', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      timeout: 300000, // 5 minutes timeout
    });

    return response.data;
  },

  // Check system health
  health: async (): Promise<any> => {
    const response = await api.get('/api/process/health');
    return response.data;
  },
};

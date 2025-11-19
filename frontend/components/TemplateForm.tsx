'use client';

import { useState } from 'react';
import { TemplateCreate, FileType } from '@/lib/types';

interface TemplateFormProps {
  onSubmit: (data: TemplateCreate) => Promise<void>;
  initialData?: TemplateCreate;
  submitLabel?: string;
}

export default function TemplateForm({ onSubmit, initialData, submitLabel = 'Create Template' }: TemplateFormProps) {
  const [formData, setFormData] = useState<TemplateCreate>(
    initialData || {
      name: '',
      file_type: 'PPR-Rx',
      prompt: '',
      formatting_instructions: '',
    }
  );
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);

    try {
      await onSubmit(formData);
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || 'Failed to save template');
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
          {error}
        </div>
      )}

      <div>
        <label htmlFor="name" className="block text-sm font-medium text-gray-700 mb-2">
          Template Name
        </label>
        <input
          type="text"
          id="name"
          required
          value={formData.name}
          onChange={(e) => setFormData({ ...formData, name: e.target.value })}
          className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
          placeholder="e.g., PPR Analysis Template"
        />
      </div>

      <div>
        <label htmlFor="file_type" className="block text-sm font-medium text-gray-700 mb-2">
          File Type
        </label>
        <select
          id="file_type"
          required
          value={formData.file_type}
          onChange={(e) => setFormData({ ...formData, file_type: e.target.value as FileType })}
          className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
        >
          <option value="PPR-Rx">PPR-Rx</option>
          <option value="PPR-Vx">PPR-Vx</option>
        </select>
      </div>

      <div>
        <label htmlFor="prompt" className="block text-sm font-medium text-gray-700 mb-2">
          Analysis Prompt
        </label>
        <textarea
          id="prompt"
          required
          rows={6}
          value={formData.prompt}
          onChange={(e) => setFormData({ ...formData, prompt: e.target.value })}
          className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
          placeholder="Enter the prompt for AI analysis..."
        />
        <p className="mt-1 text-sm text-gray-500">
          This prompt will be used to analyze the uploaded PDF files.
        </p>
      </div>

      <div>
        <label htmlFor="formatting_instructions" className="block text-sm font-medium text-gray-700 mb-2">
          Formatting Instructions (Optional)
        </label>
        <textarea
          id="formatting_instructions"
          rows={4}
          value={formData.formatting_instructions || ''}
          onChange={(e) => setFormData({ ...formData, formatting_instructions: e.target.value })}
          className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
          placeholder="Enter formatting instructions for the answer (e.g., 'Use bullet points', 'Include section headers', 'Format as numbered list')..."
        />
        <p className="mt-1 text-sm text-gray-500">
          Instructions for how the AI should format the final answer.
        </p>
      </div>

      <button
        type="submit"
        disabled={loading}
        className="w-full bg-blue-600 text-white py-2 px-4 rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed"
      >
        {loading ? 'Saving...' : submitLabel}
      </button>
    </form>
  );
}

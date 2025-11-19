'use client';

import { useState, useEffect } from 'react';
import { Template } from '@/lib/types';
import { templateApi } from '@/lib/api';
import { useRouter } from 'next/navigation';

export default function Dashboard() {
  const [templates, setTemplates] = useState<Template[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const router = useRouter();

  useEffect(() => {
    loadTemplates();
  }, []);

  const loadTemplates = async () => {
    try {
      setLoading(true);
      const data = await templateApi.getAll();
      setTemplates(data);
      setError(null);
    } catch (err: any) {
      setError('Failed to load templates');
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (id: string, name: string) => {
    if (!confirm(`Are you sure you want to delete "${name}"?`)) {
      return;
    }

    try {
      await templateApi.delete(id);
      await loadTemplates();
    } catch (err: any) {
      alert('Failed to delete template');
    }
  };

  const handleRun = (templateId: string) => {
    router.push(`/run/${templateId}`);
  };

  if (loading) {
    return (
      <div className="text-center py-12">
        <div className="inline-block h-8 w-8 animate-spin rounded-full border-4 border-solid border-blue-600 border-r-transparent"></div>
        <p className="mt-4 text-gray-600">Loading templates...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
        {error}
      </div>
    );
  }

  if (templates.length === 0) {
    return (
      <div className="text-center py-12 bg-gray-50 rounded-lg border-2 border-dashed border-gray-300">
        <svg
          className="mx-auto h-12 w-12 text-gray-400"
          fill="none"
          viewBox="0 0 24 24"
          stroke="currentColor"
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth={2}
            d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
          />
        </svg>
        <h3 className="mt-4 text-lg font-medium text-gray-900">No templates yet</h3>
        <p className="mt-2 text-gray-500">
          Get started by creating your first template.
        </p>
        <button
          onClick={() => router.push('/create')}
          className="mt-6 bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700"
        >
          Create Template
        </button>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {templates.map((template) => (
        <div
          key={template.id}
          className="border border-gray-200 rounded-lg p-6 hover:shadow-md transition-shadow"
        >
          <div className="flex justify-between items-start">
            <div className="flex-1">
              <h3 className="text-xl font-semibold text-gray-900">{template.name}</h3>
              <p className="mt-1 text-sm text-gray-500">
                Type: <span className="font-medium">{template.file_type}</span>
              </p>
              <div className="mt-2">
                <p className="text-sm font-medium text-gray-600">Analysis Prompt:</p>
                <p className="text-gray-700 line-clamp-2">{template.prompt}</p>
              </div>
              {template.formatting_instructions && (
                <div className="mt-2">
                  <p className="text-sm font-medium text-gray-600">Formatting Instructions:</p>
                  <p className="text-gray-700 line-clamp-2">{template.formatting_instructions}</p>
                </div>
              )}
              <p className="mt-2 text-xs text-gray-400">
                Created: {new Date(template.created_at).toLocaleDateString()}
              </p>
            </div>
            <div className="ml-4 flex gap-2">
              <button
                onClick={() => handleRun(template.id)}
                className="bg-green-600 text-white px-4 py-2 rounded-md hover:bg-green-700 text-sm"
              >
                Run
              </button>
              <button
                onClick={() => handleDelete(template.id, template.name)}
                className="bg-red-600 text-white px-4 py-2 rounded-md hover:bg-red-700 text-sm"
              >
                Delete
              </button>
            </div>
          </div>
        </div>
      ))}
    </div>
  );
}

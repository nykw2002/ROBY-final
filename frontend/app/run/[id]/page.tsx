'use client';

import { useState, useEffect } from 'react';
import { useParams, useRouter } from 'next/navigation';
import FileUpload from '@/components/FileUpload';
import ResultsDisplay from '@/components/ResultsDisplay';
import { templateApi, processingApi } from '@/lib/api';
import { Template, ProcessResponse } from '@/lib/types';

export default function RunTemplate() {
  const params = useParams();
  const router = useRouter();
  const templateId = params.id as string;

  const [template, setTemplate] = useState<Template | null>(null);
  const [files, setFiles] = useState<File[]>([]);
  const [processing, setProcessing] = useState(false);
  const [result, setResult] = useState<ProcessResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadTemplate();
  }, [templateId]);

  const loadTemplate = async () => {
    try {
      const data = await templateApi.get(templateId);
      setTemplate(data);
    } catch (err: any) {
      setError('Failed to load template');
    }
  };

  const handleProcess = async () => {
    if (files.length === 0) {
      alert('Please select at least one PDF file');
      return;
    }

    setProcessing(true);
    setError(null);
    setResult(null);

    try {
      const response = await processingApi.processFiles(templateId, files);
      setResult(response);
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || 'Processing failed');
    } finally {
      setProcessing(false);
    }
  };

  if (!template) {
    return (
      <div className="text-center py-12">
        <div className="inline-block h-8 w-8 animate-spin rounded-full border-4 border-solid border-blue-600 border-r-transparent"></div>
        <p className="mt-4 text-gray-600">Loading template...</p>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto">
      <div className="mb-8">
        <button
          onClick={() => router.push('/')}
          className="text-blue-600 hover:text-blue-700 mb-4 flex items-center"
        >
          ← Back to Dashboard
        </button>
        <h1 className="text-3xl font-bold text-gray-900">{template.name}</h1>
        <p className="mt-2 text-gray-600">Type: {template.file_type}</p>
        <div className="mt-4 bg-gray-50 border border-gray-200 rounded-lg p-4">
          <h3 className="font-semibold text-gray-900 mb-2">Analysis Prompt:</h3>
          <p className="text-gray-700">{template.prompt}</p>
        </div>
      </div>

      {error && (
        <div className="mb-6 bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
          {error}
        </div>
      )}

      {!result && (
        <div className="bg-white rounded-lg shadow p-8">
          <h2 className="text-xl font-semibold text-gray-900 mb-6">Upload PDF Files</h2>
          <FileUpload onFilesSelected={setFiles} />

          <button
            onClick={handleProcess}
            disabled={processing || files.length === 0}
            className="mt-6 w-full bg-green-600 text-white py-3 px-4 rounded-md hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-green-500 disabled:opacity-50 disabled:cursor-not-allowed font-medium text-lg"
          >
            {processing ? (
              <span className="flex items-center justify-center">
                <svg
                  className="animate-spin -ml-1 mr-3 h-5 w-5 text-white"
                  xmlns="http://www.w3.org/2000/svg"
                  fill="none"
                  viewBox="0 0 24 24"
                >
                  <circle
                    className="opacity-25"
                    cx="12"
                    cy="12"
                    r="10"
                    stroke="currentColor"
                    strokeWidth="4"
                  ></circle>
                  <path
                    className="opacity-75"
                    fill="currentColor"
                    d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                  ></path>
                </svg>
                Processing... This may take a few minutes
              </span>
            ) : (
              'Run Analysis'
            )}
          </button>
        </div>
      )}

      {result && (
        <div>
          <ResultsDisplay result={result} />
          <button
            onClick={() => {
              setResult(null);
              setFiles([]);
            }}
            className="mt-6 w-full bg-blue-600 text-white py-3 px-4 rounded-md hover:bg-blue-700 font-medium"
          >
            Run Another Analysis
          </button>
        </div>
      )}
    </div>
  );
}

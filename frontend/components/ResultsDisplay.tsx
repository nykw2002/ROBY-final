'use client';

import { ProcessResponse } from '@/lib/types';

interface ResultsDisplayProps {
  result: ProcessResponse;
}

export default function ResultsDisplay({ result }: ResultsDisplayProps) {
  const getScoreColor = (score: number): string => {
    if (score >= 0.8) return 'text-green-600';
    if (score >= 0.6) return 'text-yellow-600';
    return 'text-red-600';
  };

  const getScoreBackground = (score: number): string => {
    if (score >= 0.8) return 'bg-green-100';
    if (score >= 0.6) return 'bg-yellow-100';
    return 'bg-red-100';
  };

  const formatScore = (score: number): string => {
    return (score * 100).toFixed(1) + '%';
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
        <h2 className="text-xl font-bold text-gray-900">Analysis Results</h2>
        <p className="text-sm text-gray-600 mt-1">Template: {result.template_name}</p>
        {result.processing_time && (
          <p className="text-xs text-gray-500 mt-1">
            Processing time: {result.processing_time.toFixed(2)}s
          </p>
        )}
      </div>

      {/* AI Answer */}
      <div className="bg-white border border-gray-200 rounded-lg p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-3">AI Answer</h3>
        <div className="prose max-w-none">
          <pre className="whitespace-pre-wrap text-gray-800 font-sans">{result.answer}</pre>
        </div>
      </div>

      {/* Evaluation Metrics */}
      {result.metrics && (
        <div className="bg-white border border-gray-200 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Evaluation Metrics</h3>

          {/* Overall Score */}
          <div className={`mb-6 p-4 rounded-lg ${getScoreBackground(result.metrics.overall_score)}`}>
            <div className="flex items-center justify-between">
              <span className="font-semibold text-gray-900">Overall Score</span>
              <span className={`text-2xl font-bold ${getScoreColor(result.metrics.overall_score)}`}>
                {formatScore(result.metrics.overall_score)}
              </span>
            </div>
            {result.metrics.needs_review && (
              <div className="mt-2 bg-yellow-50 border border-yellow-300 text-yellow-800 px-3 py-2 rounded text-sm">
                ⚠️ This answer needs review (score below 80%)
              </div>
            )}
          </div>

          {/* Individual Metrics */}
          <div className="space-y-4">
            {/* Groundedness */}
            <div className="border border-gray-200 rounded-lg p-4">
              <div className="flex items-center justify-between mb-2">
                <h4 className="font-semibold text-gray-900">Groundedness (Claims Verification)</h4>
                <span className={`font-bold ${getScoreColor(result.metrics.groundedness.score)}`}>
                  {formatScore(result.metrics.groundedness.score)}
                </span>
              </div>
              <p className="text-sm text-gray-600">{result.metrics.groundedness.justification}</p>
            </div>

            {/* Accuracy */}
            <div className="border border-gray-200 rounded-lg p-4">
              <div className="flex items-center justify-between mb-2">
                <h4 className="font-semibold text-gray-900">Accuracy (Fact Checking)</h4>
                <span className={`font-bold ${getScoreColor(result.metrics.accuracy.score)}`}>
                  {formatScore(result.metrics.accuracy.score)}
                </span>
              </div>
              <p className="text-sm text-gray-600">{result.metrics.accuracy.justification}</p>
            </div>

            {/* Relevance */}
            <div className="border border-gray-200 rounded-lg p-4">
              <div className="flex items-center justify-between mb-2">
                <h4 className="font-semibold text-gray-900">Relevance (Query Alignment)</h4>
                <span className={`font-bold ${getScoreColor(result.metrics.relevance.score)}`}>
                  {formatScore(result.metrics.relevance.score)}
                </span>
              </div>
              <p className="text-sm text-gray-600">{result.metrics.relevance.justification}</p>
            </div>
          </div>

          {/* Scoring Guide */}
          <div className="mt-6 p-4 bg-gray-50 rounded-lg text-xs text-gray-600">
            <p className="font-semibold mb-2">Scoring Guide:</p>
            <ul className="space-y-1">
              <li>• <span className="text-green-600 font-medium">80-100%</span>: Excellent quality</li>
              <li>• <span className="text-yellow-600 font-medium">60-79%</span>: Good, minor issues</li>
              <li>• <span className="text-red-600 font-medium">Below 60%</span>: Needs improvement</li>
            </ul>
          </div>
        </div>
      )}
    </div>
  );
}

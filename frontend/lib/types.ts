/**
 * TypeScript types for the application
 */

export type FileType = "PPR-Rx" | "PPR-Vx";

export interface Template {
  id: string;
  name: string;
  file_type: FileType;
  prompt: string;
  formatting_instructions?: string;
  created_at: string;
  updated_at: string;
}

export interface TemplateCreate {
  name: string;
  file_type: FileType;
  prompt: string;
  formatting_instructions?: string;
}

export interface MetricScore {
  score: number;
  justification: string;
}

export interface EvaluationMetrics {
  groundedness: MetricScore;
  accuracy: MetricScore;
  relevance: MetricScore;
  overall_score: number;
  needs_review: boolean;
}

export interface ProcessResponse {
  request_id: string;
  template_name: string;
  answer: string;
  metrics?: EvaluationMetrics;
  processing_time?: number;
}

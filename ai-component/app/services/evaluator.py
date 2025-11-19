"""
Evaluation service for assessing AI responses.
Implements Groundedness, Accuracy, and Relevance metrics.
"""
import os
import json
from typing import Dict, List
import anthropic

from ..models.schemas import MetricScore, EvaluationMetrics


class AIEvaluator:
    """Evaluates AI responses using Groundedness, Accuracy, and Relevance metrics."""

    def __init__(self, api_key: str = None):
        """
        Initialize the AI Evaluator.

        Args:
            api_key: Anthropic API key (falls back to environment variable)
        """
        self.api_key = api_key or os.getenv('ANTHROPIC_API_KEY')
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY not provided or not set in environment")

        self.client = anthropic.Anthropic(api_key=self.api_key)

    def evaluate(
        self,
        question: str,
        answer: str,
        source_documents: List[Dict[str, str]]
    ) -> EvaluationMetrics:
        """
        Evaluate an AI answer against source documents.

        Args:
            question: Original question/prompt
            answer: AI-generated answer to evaluate
            source_documents: List of source document dictionaries with 'filename' and 'content'

        Returns:
            EvaluationMetrics with scores and justifications
        """
        # Build evaluation prompt
        evaluation_prompt = self._build_evaluation_prompt(
            question,
            answer,
            source_documents
        )

        try:
            # Make API call for evaluation
            response = self.client.messages.create(
                model="claude-sonnet-4-20250514",  # Claude Sonnet 4
                max_tokens=8000,  # Increased for detailed justifications
                system=self._get_system_message(),
                messages=[
                    {
                        "role": "user",
                        "content": evaluation_prompt
                    }
                ],
                temperature=0.0  # Use deterministic evaluation
            )

            # Extract response text
            response_text = ""
            for content_block in response.content:
                if content_block.type == "text":
                    response_text += content_block.text

            # Parse the evaluation results
            metrics = self._parse_evaluation_response(response_text)

            return metrics

        except Exception as e:
            raise Exception(f"Evaluation failed: {str(e)}")

    def _get_system_message(self) -> str:
        """Get the system message for evaluation."""
        return """You are an expert evaluator assessing the quality of AI-generated answers.

Your task is to evaluate answers based on three key metrics:

1. **Groundedness** (Claims Verification): Measures whether claims in the answer are supported by verifiable data from the source documents.
   - 1.0: Every claim is directly supported by explicit statements in the documents
   - 0.8: Most claims supported, minor details inferred reasonably
   - 0.6: Some claims supported, but significant inferences without direct evidence
   - 0.4: Many claims lack document support
   - 0.2: Most claims are unsupported or contradict documents
   - 0.0: Answer is entirely unsupported by documents

2. **Accuracy** (Fact Checking): Measures whether the answer is factually correct according to the source documents.
   - 1.0: Completely accurate, no errors
   - 0.8: Accurate with only trivial/formatting differences
   - 0.6: Mostly accurate but contains minor factual errors
   - 0.4: Contains several factual errors
   - 0.2: Many significant factual errors
   - 0.0: Fundamentally incorrect

3. **Relevance** (Query Alignment): Measures whether the answer directly addresses what the user asked.
   - 1.0: Perfectly addresses the question, no extraneous information
   - 0.8: Addresses question well, minor tangential details
   - 0.6: Partially addresses question, some irrelevant content
   - 0.4: Loosely related but misses key aspects
   - 0.2: Mostly irrelevant to the question
   - 0.0: Completely irrelevant

You must return your evaluation in the following JSON format:
{
  "groundedness": {
    "score": <float between 0.0 and 1.0>,
    "justification": "<detailed explanation>"
  },
  "accuracy": {
    "score": <float between 0.0 and 1.0>,
    "justification": "<detailed explanation>"
  },
  "relevance": {
    "score": <float between 0.0 and 1.0>,
    "justification": "<detailed explanation>"
  }
}

Be thorough and specific in your justifications. Reference specific parts of the answer and source documents."""

    def _build_evaluation_prompt(
        self,
        question: str,
        answer: str,
        source_documents: List[Dict[str, str]]
    ) -> str:
        """Build the evaluation prompt."""
        # Format source documents - use full content (no truncation)
        docs_text = ""
        for i, doc in enumerate(source_documents, 1):
            docs_text += f"\n--- Extracted Text from {doc['filename']} ---\n{doc['content']}\n"

        prompt = f"""Your task is to verify the quality of an answer.

Here was the user prompt:
{question}

Here is what the AI said:
{answer}

You need to verify how correctly the AI answered based on the provided data:
{docs_text}

Evaluate the answer based on three metrics and return JSON:
1. **Groundedness**: Are all claims supported by the extracted text? (0.0 to 1.0)
2. **Accuracy**: Is the answer factually correct according to the data? (0.0 to 1.0)
3. **Relevance**: Does the answer directly address the user prompt? (0.0 to 1.0)

Return your evaluation in this JSON format:
{{
  "groundedness": {{
    "score": <float 0.0-1.0>,
    "justification": "<explain why>"
  }},
  "accuracy": {{
    "score": <float 0.0-1.0>,
    "justification": "<explain why>"
  }},
  "relevance": {{
    "score": <float 0.0-1.0>,
    "justification": "<explain why>"
  }}
}}"""

        return prompt

    def _parse_evaluation_response(self, response_text: str) -> EvaluationMetrics:
        """
        Parse the evaluation response from the AI.

        Args:
            response_text: Raw text response from the AI

        Returns:
            Parsed EvaluationMetrics
        """
        try:
            # Extract JSON from response (it might be wrapped in markdown code blocks)
            json_start = response_text.find('{')
            json_end = response_text.rfind('}') + 1

            if json_start == -1 or json_end == 0:
                raise ValueError("No JSON found in response")

            json_str = response_text[json_start:json_end]
            eval_data = json.loads(json_str)

            # Create MetricScore objects
            groundedness = MetricScore(
                score=float(eval_data["groundedness"]["score"]),
                justification=eval_data["groundedness"]["justification"]
            )

            accuracy = MetricScore(
                score=float(eval_data["accuracy"]["score"]),
                justification=eval_data["accuracy"]["justification"]
            )

            relevance = MetricScore(
                score=float(eval_data["relevance"]["score"]),
                justification=eval_data["relevance"]["justification"]
            )

            # Calculate overall score
            overall_score = (groundedness.score + accuracy.score + relevance.score) / 3.0

            # Determine if review is needed
            needs_review = overall_score < 0.8

            return EvaluationMetrics(
                groundedness=groundedness,
                accuracy=accuracy,
                relevance=relevance,
                overall_score=overall_score,
                needs_review=needs_review
            )

        except Exception as e:
            # Return default low scores if parsing fails
            return EvaluationMetrics(
                groundedness=MetricScore(
                    score=0.0,
                    justification=f"Evaluation parsing failed: {str(e)}"
                ),
                accuracy=MetricScore(
                    score=0.0,
                    justification="Evaluation parsing failed"
                ),
                relevance=MetricScore(
                    score=0.0,
                    justification="Evaluation parsing failed"
                ),
                overall_score=0.0,
                needs_review=True
            )

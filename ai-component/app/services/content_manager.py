"""
Content management utilities for handling large files.
Supports PDFs ranging from 50 to 1000+ pages.
"""
import logging

logger = logging.getLogger(__name__)

# Claude Sonnet 4 supports ~200K tokens context (~800K chars)
# We'll use conservative limits to leave room for tool calls and responses
MAX_SAFE_CONTENT_LENGTH = 500000  # 500KB chars per file (conservative)
WARNING_CONTENT_LENGTH = 300000   # 300KB chars - log warning but proceed


def check_content_size(content: str, filename: str) -> str:
    """
    Check content size and log warnings for very large files.
    Does NOT truncate - allows full content through.

    Args:
        content: Original content
        filename: Filename for logging

    Returns:
        Original content (unchanged)
    """
    content_length = len(content)

    if content_length > MAX_SAFE_CONTENT_LENGTH:
        logger.warning(
            f"File '{filename}' is very large: {content_length} chars "
            f"({content_length // 1000}KB). This may cause API timeouts or rate limits."
        )
        logger.info(f"Proceeding with full content for '{filename}'")
    elif content_length > WARNING_CONTENT_LENGTH:
        logger.info(
            f"File '{filename}' is large: {content_length} chars "
            f"({content_length // 1000}KB). Processing may take longer."
        )

    return content


def prepare_files_for_analysis(files: list[dict]) -> list[dict]:
    """
    Prepare files for AI analysis.
    Logs warnings for large files but processes all content.

    Args:
        files: List of file dicts with 'filename' and 'content'

    Returns:
        List of processed files (with full content)
    """
    processed_files = []
    total_size = 0

    for file_data in files:
        content = file_data.get("content", "")
        filename = file_data.get("filename", "unknown")

        # Check size and log warnings (but don't truncate)
        processed_content = check_content_size(content, filename)
        total_size += len(processed_content)

        processed_files.append({
            "filename": filename,
            "content": processed_content,
            "metadata": file_data.get("metadata", {})
        })

    logger.info(f"Total content size for analysis: {total_size} chars ({total_size // 1000}KB)")

    if total_size > MAX_SAFE_CONTENT_LENGTH:
        logger.warning(
            f"Total content ({total_size} chars) exceeds safe limit. "
            "Analysis may take several minutes or hit API limits."
        )

    return processed_files

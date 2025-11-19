"""
Templates API router.
Handles CRUD operations for templates.
"""
from fastapi import APIRouter, HTTPException
from typing import List
import logging

from ..models.schemas import Template, TemplateCreate
from ..services.template_storage import TemplateStorage

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/templates", tags=["templates"])

# Initialize storage
template_storage = TemplateStorage()


@router.post("", response_model=Template, status_code=201)
async def create_template(template_data: TemplateCreate):
    """
    Create a new template.

    Args:
        template_data: Template creation data

    Returns:
        Created template
    """
    try:
        template = template_storage.create_template(
            name=template_data.name,
            file_type=template_data.file_type,
            prompt=template_data.prompt,
            formatting_instructions=template_data.formatting_instructions
        )
        return template
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error creating template: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to create template")


@router.get("", response_model=List[Template])
async def get_all_templates():
    """
    Get all templates.

    Returns:
        List of templates
    """
    try:
        templates = template_storage.get_all_templates()
        return templates
    except Exception as e:
        logger.error(f"Error fetching templates: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch templates")


@router.get("/{template_id}", response_model=Template)
async def get_template(template_id: str):
    """
    Get a specific template by ID.

    Args:
        template_id: Template ID

    Returns:
        Template data
    """
    try:
        template = template_storage.get_template(template_id)
        if template is None:
            raise HTTPException(status_code=404, detail="Template not found")
        return template
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching template: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch template")


@router.put("/{template_id}", response_model=Template)
async def update_template(template_id: str, template_data: TemplateCreate):
    """
    Update a template.

    Args:
        template_id: Template ID
        template_data: Updated template data

    Returns:
        Updated template
    """
    try:
        template = template_storage.update_template(
            template_id=template_id,
            name=template_data.name,
            file_type=template_data.file_type,
            prompt=template_data.prompt,
            formatting_instructions=template_data.formatting_instructions
        )
        if template is None:
            raise HTTPException(status_code=404, detail="Template not found")
        return template
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error updating template: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to update template")


@router.delete("/{template_id}", status_code=204)
async def delete_template(template_id: str):
    """
    Delete a template.

    Args:
        template_id: Template ID
    """
    try:
        deleted = template_storage.delete_template(template_id)
        if not deleted:
            raise HTTPException(status_code=404, detail="Template not found")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting template: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to delete template")

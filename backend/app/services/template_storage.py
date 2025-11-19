"""
Template storage service.
Manages templates using local JSON file storage.
"""
import os
import json
import uuid
from datetime import datetime
from typing import List, Optional, Dict
import logging

logger = logging.getLogger(__name__)


class TemplateStorage:
    """Manages template storage using local JSON files."""

    def __init__(self, storage_path: str = None):
        """
        Initialize template storage.

        Args:
            storage_path: Path to storage directory
        """
        if storage_path is None:
            # Default to storage/templates in backend directory
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            storage_path = os.path.join(base_dir, "storage", "templates")

        self.storage_path = storage_path
        self.templates_file = os.path.join(storage_path, "templates.json")

        # Ensure storage directory exists
        os.makedirs(storage_path, exist_ok=True)

        # Initialize templates file if it doesn't exist
        if not os.path.exists(self.templates_file):
            self._save_templates([])

        logger.info(f"Template storage initialized at {self.storage_path}")

    def create_template(
        self,
        name: str,
        file_type: str,
        prompt: str,
        formatting_instructions: str = None
    ) -> Dict:
        """
        Create a new template.

        Args:
            name: Template name
            file_type: File type (PPR-Rx or PPR-Vx)
            prompt: Analysis prompt
            formatting_instructions: Optional formatting instructions

        Returns:
            Created template dict
        """
        templates = self._load_templates()

        # Check for duplicate names
        if any(t["name"] == name for t in templates):
            raise ValueError(f"Template with name '{name}' already exists")

        template = {
            "id": str(uuid.uuid4()),
            "name": name,
            "file_type": file_type,
            "prompt": prompt,
            "formatting_instructions": formatting_instructions,
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        }

        templates.append(template)
        self._save_templates(templates)

        logger.info(f"Created template: {template['id']} - {name}")
        return template

    def get_template(self, template_id: str) -> Optional[Dict]:
        """
        Get a template by ID.

        Args:
            template_id: Template ID

        Returns:
            Template dict or None if not found
        """
        templates = self._load_templates()
        for template in templates:
            if template["id"] == template_id:
                return template
        return None

    def get_all_templates(self) -> List[Dict]:
        """
        Get all templates.

        Returns:
            List of template dicts
        """
        return self._load_templates()

    def update_template(
        self,
        template_id: str,
        name: Optional[str] = None,
        file_type: Optional[str] = None,
        prompt: Optional[str] = None,
        formatting_instructions: Optional[str] = None
    ) -> Optional[Dict]:
        """
        Update a template.

        Args:
            template_id: Template ID
            name: New name (optional)
            file_type: New file type (optional)
            prompt: New prompt (optional)
            formatting_instructions: New formatting instructions (optional)

        Returns:
            Updated template dict or None if not found
        """
        templates = self._load_templates()

        for i, template in enumerate(templates):
            if template["id"] == template_id:
                if name is not None:
                    # Check for duplicate names
                    if any(t["name"] == name and t["id"] != template_id for t in templates):
                        raise ValueError(f"Template with name '{name}' already exists")
                    template["name"] = name

                if file_type is not None:
                    template["file_type"] = file_type

                if prompt is not None:
                    template["prompt"] = prompt

                if formatting_instructions is not None:
                    template["formatting_instructions"] = formatting_instructions

                template["updated_at"] = datetime.utcnow().isoformat()
                templates[i] = template
                self._save_templates(templates)

                logger.info(f"Updated template: {template_id}")
                return template

        return None

    def delete_template(self, template_id: str) -> bool:
        """
        Delete a template.

        Args:
            template_id: Template ID

        Returns:
            True if deleted, False if not found
        """
        templates = self._load_templates()
        initial_count = len(templates)

        templates = [t for t in templates if t["id"] != template_id]

        if len(templates) < initial_count:
            self._save_templates(templates)
            logger.info(f"Deleted template: {template_id}")
            return True

        return False

    def _load_templates(self) -> List[Dict]:
        """Load templates from JSON file."""
        try:
            with open(self.templates_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading templates: {str(e)}")
            return []

    def _save_templates(self, templates: List[Dict]):
        """Save templates to JSON file."""
        try:
            with open(self.templates_file, 'w') as f:
                json.dump(templates, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving templates: {str(e)}")
            raise

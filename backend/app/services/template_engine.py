import os
import logging
from pathlib import Path
from typing import Dict, Any
from jinja2 import Environment, FileSystemLoader

logger = logging.getLogger("resumeforge.services.template_engine")

TEMPLATES_DIR = Path(__file__).parent.parent / "templates"


class TemplateEngine:
    """Renders HTML resume templates using Jinja2."""

    def __init__(self):
        self.env = Environment(
            loader=FileSystemLoader(str(TEMPLATES_DIR)),
            autoescape=True
        )

    def render_template(self, template_name: str, context: Dict[str, Any]) -> str:
        """Render specified HTML template with context data."""
        filename = f"{template_name.lower()}.html"
        if not (TEMPLATES_DIR / filename).exists():
            filename = "modern.html"  # Fallback template

        template = self.env.get_template(filename)
        return template.render(**context)


template_engine = TemplateEngine()

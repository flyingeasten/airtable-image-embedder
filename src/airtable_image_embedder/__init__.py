"""Airtable Image Embedder package."""

from .models import PipelineOptions, RunSummary
from .pipeline import run_embed_pipeline

__all__ = ["PipelineOptions", "RunSummary", "run_embed_pipeline"]
__version__ = "0.1.0"

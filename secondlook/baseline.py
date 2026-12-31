"""A plain keyword filter, for comparison. This is NOT any vendor's product."""
import re
from .models import Resume
from .readers import as_text

NEEDED = [r"data pipelines?|\bETL\b|\bELT\b", r"snowflake|bigquery|redshift|databricks", r"\bsql\b"]


def keyword_filter(resume: Resume) -> bool:
    text = as_text(resume)
    return bool(resume.work_authorized) and all(re.search(p, text, re.I) for p in NEEDED)

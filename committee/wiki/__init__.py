"""Wiki integration — read, write, and format Foam wiki pages."""

from committee.wiki.frontmatter import generate_frontmatter
from committee.wiki.reader import find_cross_refs
from committee.wiki.writer import write_analysis

__all__ = ["generate_frontmatter", "find_cross_refs", "write_analysis"]

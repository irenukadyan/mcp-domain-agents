"""
Module: skill_loader.py
Purpose:
    Implements Progressive Skill Disclosure by dynamically loading all Markdown playbooks (`*.md`)
    inside a Domain Pack's `skills/` directory on demand, keeping base agent prompts compact.
"""

from pathlib import Path

class OnDemandSkillLoader:
    """Auto-discovers and loads one or many Markdown skill playbooks from `skills_dir`."""

    def __init__(self, skills_dir: str):
        self.skills_dir = Path(skills_dir)

    def load_all_skills(self) -> str:
        """Reads and concatenates all `.md` skill files in `skills_dir`."""
        if not self.skills_dir.exists():
            return "Standard compliance verification rules."
        md_files = sorted(self.skills_dir.glob("*.md"))
        if not md_files:
            return "Standard compliance verification rules."
        return "\n\n---\n\n".join(
            f"### SKILL PLAYBOOK: {f.stem}\n{f.read_text(encoding='utf-8').strip()}"
            for f in md_files
        )

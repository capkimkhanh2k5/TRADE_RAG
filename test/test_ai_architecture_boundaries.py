"""Architecture boundary tests enforcing clean separation between logistics_wizard and apps/ai_service."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WIZARD_DIR = ROOT / "apps" / "logistics_wizard" / "logistics_wizard"
AI_SERVICE_DIRS = [
    ROOT / "apps" / "ai_service" / "core",
    ROOT / "apps" / "ai_service" / "ai_agent",
    ROOT / "apps" / "ai_service" / "api",
]


class TestAiArchitectureBoundaries(unittest.TestCase):
    def test_no_inline_system_prompts_or_direct_llm_http_in_logistics_wizard(self):
        role_system_re = re.compile(r"""["']role["']\s*:\s*["']system["']""")
        sys_prompt_re = re.compile(r"\b[A-Z_]*SYSTEM_PROMPT\b")
        direct_llm_re = re.compile(r"cliproxyapi:8317|api\.groq\.com/openai")

        violations = []
        for py_file in sorted(WIZARD_DIR.rglob("*.py")):
            text = py_file.read_text(encoding="utf-8")
            rel = str(py_file.relative_to(ROOT))
            if role_system_re.search(text):
                violations.append(f"{rel}: contains inline 'role': 'system'")
            if sys_prompt_re.search(text):
                violations.append(f"{rel}: contains SYSTEM_PROMPT definition/reference")
            if direct_llm_re.search(text):
                violations.append(f"{rel}: contains direct LLM provider URL")

        self.assertEqual(violations, [], "\n".join(violations))

    def test_no_frappe_imports_in_ai_agent_service(self):
        frappe_import_re = re.compile(r"^\s*(?:import\s+frappe|from\s+frappe\b)", re.MULTILINE)
        violations = []
        for base in AI_SERVICE_DIRS:
            for py_file in sorted(base.rglob("*.py")):
                text = py_file.read_text(encoding="utf-8")
                if frappe_import_re.search(text):
                    violations.append(str(py_file.relative_to(ROOT)))

        self.assertEqual(violations, [], f"Forbidden frappe import in ai_service: {violations}")


if __name__ == "__main__":
    unittest.main()

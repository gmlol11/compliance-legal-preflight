"""Backward-compatibility shim.

The ad-hoc ``MockRulesEngine`` was replaced by the structured
:class:`~app.rules.legal_rules_engine.LegalRulesEngine`. This module re-exports
the new names so any lingering imports keep working.

Prefer importing from :mod:`app.rules.legal_rules_engine` in new code.
"""
from app.rules.legal_rules_engine import LegalCheckData, LegalRulesEngine

# Legacy alias.
MockRulesEngine = LegalRulesEngine

__all__ = ["LegalCheckData", "LegalRulesEngine", "MockRulesEngine"]

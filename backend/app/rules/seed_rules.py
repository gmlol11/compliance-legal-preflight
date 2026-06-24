"""Structured legal rules seed pack (v1).

A declarative starting set of compliance rules consumed by
:class:`~app.rules.legal_rules_engine.LegalRulesEngine`. Each rule follows a
fixed schema so the set can later be moved to the database / an admin UI without
changing the engine. This is an MVP rule pack — not legal advice.

Rule schema::

    {
      "rule_id": str,
      "title": str,
      "category": "general|financial_services|medicine|promo_discount|any",
      "channels": ["internet", "social", "any", ...],
      "trigger": {
        "claim_types": [str, ...],   # fire when any of these claim types present
        "keywords": [str, ...],      # presence keywords (for presence checks)
        "requires_channel": str|None # channel the rule is scoped to (or None)
      },
      "severity": "low|medium|high|critical",
      "human_review_default": bool,
      "message_template": str,       # shown when the rule raises an issue
      "recommendation_template": str
    }
"""

SEED_RULES: list[dict] = [
    {
        "rule_id": "ad_label_presence",
        "title": "Наличие пометки «Реклама»",
        "category": "general",
        "channels": ["any"],
        "trigger": {"claim_types": [], "keywords": ["реклама"], "requires_channel": None},
        "severity": "medium",
        "human_review_default": False,
        "message_template": 'Обязательная пометка «Реклама» не обнаружена в тексте.',
        "recommendation_template": "Добавить чёткую пометку «Реклама» в креатив.",
    },
    {
        "rule_id": "advertiser_info_presence",
        "title": "Сведения о рекламодателе",
        "category": "general",
        "channels": ["any"],
        "trigger": {
            "claim_types": [],
            "keywords": ["ООО", "ОАО", "АО", "ИП", "ИНН", "ОГРН", "рекламодател"],
            "requires_channel": None,
        },
        "severity": "medium",
        "human_review_default": False,
        "message_template": "Не обнаружены сведения о рекламодателе (наименование/ИНН/ОГРН).",
        "recommendation_template": (
            "Указать сведения о рекламодателе: наименование (ООО/ИП), ИНН или ОГРН."
        ),
    },
    {
        "rule_id": "erid_presence_for_internet",
        "title": "Наличие токена erid (для интернет-рекламы)",
        "category": "general",
        "channels": ["internet", "social"],
        "trigger": {"claim_types": [], "keywords": ["erid", "токен"], "requires_channel": "internet"},
        "severity": "high",
        "human_review_default": False,
        "message_template": "Для интернет-рекламы не обнаружен идентификатор erid (токен).",
        "recommendation_template": (
            "Получить и разместить идентификатор рекламы (erid) до запуска размещения."
        ),
    },
    {
        "rule_id": "legal_text_presence",
        "title": "Наличие legal/disclaimer",
        "category": "general",
        "channels": ["any"],
        "trigger": {"claim_types": [], "keywords": [], "requires_channel": None},
        "severity": "medium",
        "human_review_default": False,
        "message_template": "Legal/disclaimer не обнаружен.",
        "recommendation_template": "Добавить обязательный disclaimer с условиями предложения.",
    },
    {
        "rule_id": "legal_text_readability",
        "title": "Читаемость legal/disclaimer",
        "category": "general",
        "channels": ["any"],
        "trigger": {"claim_types": [], "keywords": [], "requires_channel": None},
        "severity": "medium",
        "human_review_default": False,
        "message_template": "Legal/disclaimer обнаружен, но может быть недостаточно читаемым.",
        "recommendation_template": (
            "Проверить размер, контрастность и длительность показа legal/disclaimer."
        ),
    },
    {
        "rule_id": "superiority_claim_requires_evidence",
        "title": "Превосходные утверждения требуют подтверждения",
        "category": "general",
        "channels": ["any"],
        "trigger": {"claim_types": ["superiority"], "keywords": [], "requires_channel": None},
        "severity": "high",
        "human_review_default": False,
        "message_template": (
            "Обнаружены превосходные утверждения («лучший», «№1» и т.п.), "
            "требующие документального подтверждения."
        ),
        "recommendation_template": (
            "Подготовить доказательства (исследования, сравнения, источники) "
            "для заявленного превосходства."
        ),
    },
    {
        "rule_id": "guarantee_claim_requires_evidence",
        "title": "Гарантийные утверждения требуют подтверждения",
        "category": "general",
        "channels": ["any"],
        "trigger": {"claim_types": ["guarantee"], "keywords": [], "requires_channel": None},
        "severity": "high",
        "human_review_default": False,
        "message_template": (
            "Обнаружены гарантийные утверждения («гарантия», «100% результат»), "
            "требующие подтверждения и оговорок."
        ),
        "recommendation_template": (
            "Подтвердить гарантии документально и добавить необходимые оговорки/условия."
        ),
    },
    {
        "rule_id": "promo_conditions_presence",
        "title": "Раскрытие условий акции/скидки",
        "category": "promo_discount",
        "channels": ["any"],
        "trigger": {
            "claim_types": ["discount", "promo", "price"],
            "keywords": [],
            "requires_channel": None,
        },
        "severity": "medium",
        "human_review_default": False,
        "message_template": (
            "Обнаружены акции/скидки/цены; необходимо раскрыть условия и срок действия."
        ),
        "recommendation_template": (
            "Указать полные условия акции/скидки: сроки, ограничения и порядок участия."
        ),
    },
    {
        "rule_id": "financial_claim_requires_review",
        "title": "Финансовые утверждения требуют проверки",
        "category": "financial_services",
        "channels": ["any"],
        "trigger": {"claim_types": ["financial"], "keywords": [], "requires_channel": None},
        "severity": "high",
        "human_review_default": True,
        "message_template": (
            "Обнаружено финансовое утверждение, требующее проверки условий и подтверждений."
        ),
        "recommendation_template": (
            "Направить материал на ручную юридическую проверку финансовых условий."
        ),
    },
    {
        "rule_id": "medical_claim_requires_review",
        "title": "Медицинские утверждения требуют проверки",
        "category": "medicine",
        "channels": ["any"],
        "trigger": {"claim_types": ["medical"], "keywords": [], "requires_channel": None},
        "severity": "high",
        "human_review_default": True,
        "message_template": (
            "Обнаружено медицинское утверждение; требуется проверка обязательных "
            "предупреждений и противопоказаний."
        ),
        "recommendation_template": (
            "Направить на юридическую проверку; убедиться в наличии предупреждения "
            "о противопоказаниях и необходимости консультации специалиста."
        ),
    },
]

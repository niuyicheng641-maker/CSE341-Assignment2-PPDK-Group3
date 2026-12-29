"""Optional read-only Member 1 integration point.

Configure MEMBER1_REWARD_REPORT_PROVIDER to a dotted Python function after
Member 1 supplies its Reward Service. It must return a JSON-compatible
dictionary e.g. {"total_points": 12, "achievements": ["First activity"]}.
The ID is already scoped by the dashboard service. No synthetic rewards.
"""
from django.conf import settings
from django.utils.module_loading import import_string

def reward_summary(learner_id):
    provider = getattr(settings, "MEMBER1_REWARD_REPORT_PROVIDER", None)
    if not provider:
        return {"available": False, "total_points": None, "achievements": []}
    result = import_string(provider)(learner_id)
    return {"available": True, "total_points": result["total_points"],
            "achievements": result.get("achievements", [])}

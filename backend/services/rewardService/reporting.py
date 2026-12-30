"""Read the configured reward service only after checking learner access."""
from django.conf import settings
from django.utils.module_loading import import_string

def reward_summary(learner_id):
    provider = getattr(settings, "MEMBER1_REWARD_REPORT_PROVIDER", None)
    if not provider:
        return {"available": False, "total_points": None, "achievements": []}
    result = import_string(provider)(learner_id)
    return {"available": True, "total_points": result["total_points"],
            "achievements": result.get("achievements", [])}

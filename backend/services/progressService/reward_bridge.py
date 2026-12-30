"""Optional adapter for Member 1's reward allocation service.

Handler must be idempotent by completion_id (database unique constraint),
including when an accepted progress record is replayed. Use the same Django
database transaction and do not make irreversible external side effects.
No handler is set while Member 1's module is unavailable.
"""
from django.conf import settings
from django.utils.module_loading import import_string

def award_for_completion(record):
    if record.activity_id in {"member4-demo-math", "member4-practice-counting"}:
        return  # Member 4 activities are outside the Member 1 rewards catalogue.
    handler = getattr(settings, "MEMBER1_REWARD_COMPLETION_HANDLER", None)
    if handler:
        import_string(handler)(
            completion_id=str(record.completion_id),
            learner_id=record.learner_id,
            activity_id=record.activity_id,
            category=record.category,
            score=record.score,
        )

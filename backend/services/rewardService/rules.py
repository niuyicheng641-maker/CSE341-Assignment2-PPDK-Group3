import json
import re
from django.conf import settings
from repository import learning

_BADGES = json.loads((settings.REPO_ROOT / "database" / "garden_badges.json").read_text(encoding="utf8"))

def allocate(attempt):
    # Every completed exercise earns a star, with bonuses for first tries.
    stars = 1 + (attempt.score * 2 >= attempt.total) + (attempt.score == attempt.total)
    return learning.award(attempt, stars)


def report(learner_id):
    """Use the same family and level rules as the child's badge shelf."""
    earned = learning.reward_totals(learner_id)
    if not earned:
        return {"total_points": 0, "achievements": []}
    titles = learning.activity_titles()
    tracks = sorted(code for code in titles if not code.endswith(("-l2", "-l3")))
    unlocked = {re.sub(r"-l[23]$", "", row["attempt__activity_id"]) for row in earned}
    badges = [_BADGES.get(code, titles[code]) for code in tracks if code in unlocked]
    if tracks and len(badges) == len(tracks):
        badges.append("Garden Champion")
    return {"total_points": sum(row["total"] for row in earned), "achievements": badges}

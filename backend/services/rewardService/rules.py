from repository import learning


def allocate(attempt):
    # Every completed exercise earns a star, with bonuses for first tries.
    stars = 1 + (attempt.score * 2 >= attempt.total) + (attempt.score == attempt.total)
    return learning.award(attempt, stars)

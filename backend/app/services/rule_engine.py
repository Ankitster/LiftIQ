from app.schemas.workout import NextSuggestion


def build_next_suggestion(
    weight: float | None,
    reps: int | None,
    is_failure: bool,
    is_warmup: bool,
) -> NextSuggestion:
    if weight is None:
        return NextSuggestion(weight=None, reps=reps, rationale=None)

    if is_warmup:
        return NextSuggestion(weight=weight, reps=reps, rationale="warmup")

    if is_failure:
        return NextSuggestion(weight=round(weight * 0.95, 2), reps=reps, rationale="recovery")

    if reps is None:
        return NextSuggestion(weight=weight, reps=None, rationale="maintain")

    if reps >= 12:
        return NextSuggestion(weight=round(weight + 2.5, 2), reps=reps, rationale="weight_progression")

    return NextSuggestion(weight=weight, reps=reps + 1, rationale="rep_progression")

from __future__ import annotations

import csv
import json
from pathlib import Path
import sys

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

backend_dir = Path(__file__).resolve().parents[1]
if str(backend_dir) not in sys.path:
    sys.path.append(str(backend_dir))

from app.db.session import SessionLocal
from app.models.exercise import Exercise, ExerciseFormCue, ExerciseSubstitution, ExerciseSynonym


def normalize_text(value: str | None) -> str | None:
    if value is None:
        return None

    cleaned = value.strip()
    if not cleaned:
        return None

    lowered = cleaned.lower()
    if lowered in {"null", "none", "nan"}:
        return None

    return cleaned


def parse_optional_int(value: str | None) -> int | None:
    cleaned = normalize_text(value)
    if cleaned is None:
        return None

    return int(float(cleaned))


def parse_optional_float(value: str | None) -> float | None:
    cleaned = normalize_text(value)
    if cleaned is None:
        return None

    return float(cleaned)


def dedupe_preserve_order(values: list[str]) -> list[str]:
    output: list[str] = []
    seen: set[str] = set()

    for value in values:
        normalized = value.lower()
        if normalized in seen:
            continue
        seen.add(normalized)
        output.append(value)

    return output


def parse_list_field(value: str | None) -> list[str]:
    cleaned = normalize_text(value)
    if cleaned is None:
        return []

    if cleaned.startswith("[") and cleaned.endswith("]"):
        try:
            parsed = json.loads(cleaned)
            if isinstance(parsed, list):
                parsed_values = [
                    item.strip()
                    for item in parsed
                    if isinstance(item, str) and item.strip()
                ]
                return dedupe_preserve_order(parsed_values)
        except json.JSONDecodeError:
            pass

    separator = "|"
    if "|" not in cleaned and ";" in cleaned:
        separator = ";"
    if "|" not in cleaned and ";" not in cleaned and "," in cleaned:
        separator = ","

    split_values = [part.strip() for part in cleaned.split(separator) if part.strip()]
    return dedupe_preserve_order(split_values)


def read_first_value(row: dict[str, str], keys: list[str]) -> str | None:
    for key in keys:
        if key in row:
            value = normalize_text(row[key])
            if value is not None:
                return value
    return None


def load_csv_rows(csv_path: Path) -> list[dict[str, str]]:
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")
    if csv_path.stat().st_size == 0:
        raise ValueError(f"CSV file is empty: {csv_path}")

    with csv_path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames is None:
            raise ValueError("CSV header is missing.")

        rows: list[dict[str, str]] = []
        for raw_row in reader:
            if raw_row is None:
                continue
            rows.append({key: value or "" for key, value in raw_row.items()})

    return rows


def build_exercise_payload(row: dict[str, str]) -> dict[str, object]:
    name = read_first_value(row, ["name"])
    canonical_name = read_first_value(row, ["canonical_name"])

    if name is None or canonical_name is None:
        raise ValueError("Missing required exercise name or canonical_name.")

    secondary_muscles = parse_list_field(read_first_value(row, ["secondary_muscles"]))
    equipment = parse_list_field(read_first_value(row, ["equipment"]))

    payload: dict[str, object] = {
        "name": name,
        "canonical_name": canonical_name,
        "primary_muscle": read_first_value(row, ["primary_muscle"]),
        "secondary_muscles": secondary_muscles or None,
        "category": read_first_value(row, ["category"]),
        "movement_pattern": read_first_value(row, ["movement_pattern"]),
        "typical_rep_min": parse_optional_int(read_first_value(row, ["typical_rep_min"])),
        "typical_rep_max": parse_optional_int(read_first_value(row, ["typical_rep_max"])),
        "progression_type": read_first_value(row, ["progression_type"]),
        "weight_increment": parse_optional_float(
            read_first_value(row, ["weight_increment", "weight_increment_kg"])
        ),
        "fatigue_profile": read_first_value(row, ["fatigue_profile"]),
        "progression_speed": read_first_value(row, ["progression_speed"]),
        "equipment": equipment or None,
    }
    return payload


def clear_related_rows(db: Session, exercise_ids: list[object]) -> None:
    if not exercise_ids:
        return

    db.query(ExerciseSynonym).filter(ExerciseSynonym.exercise_id.in_(exercise_ids)).delete(
        synchronize_session=False
    )
    db.query(ExerciseFormCue).filter(ExerciseFormCue.exercise_id.in_(exercise_ids)).delete(
        synchronize_session=False
    )
    db.query(ExerciseSubstitution).filter(ExerciseSubstitution.exercise_id.in_(exercise_ids)).delete(
        synchronize_session=False
    )


def seed_exercises() -> None:
    scripts_dir = Path(__file__).resolve().parent
    csv_path = scripts_dir / "data" / "knowledge-base.csv"
    rows = load_csv_rows(csv_path)

    inserted_exercises = 0
    inserted_synonyms = 0
    inserted_cues = 0
    inserted_substitutions = 0
    failures = 0

    with SessionLocal() as db:
        try:
            existing_exercises = db.scalars(select(Exercise)).all()
            exercise_map = {exercise.canonical_name.lower(): exercise for exercise in existing_exercises}

            exercise_row_pairs: list[tuple[Exercise, dict[str, str], int]] = []

            for line_number, row in enumerate(rows, start=2):
                try:
                    payload = build_exercise_payload(row)
                    canonical_name = str(payload["canonical_name"]).lower()

                    existing_exercise = exercise_map.get(canonical_name)
                    if existing_exercise is None:
                        exercise = Exercise(**payload)
                        db.add(exercise)
                        db.flush()
                        exercise_map[canonical_name] = exercise
                        inserted_exercises += 1
                    else:
                        exercise = existing_exercise
                        for key, value in payload.items():
                            setattr(exercise, key, value)

                    exercise_row_pairs.append((exercise, row, line_number))
                except (ValueError, TypeError) as error:
                    failures += 1
                    print(f"[seed_exercises] row {line_number} failed: {error}")

            exercise_ids = [exercise.id for exercise, _, _ in exercise_row_pairs if exercise.id is not None]
            clear_related_rows(db, exercise_ids)

            for exercise, row, line_number in exercise_row_pairs:
                if exercise.id is None:
                    failures += 1
                    print(f"[seed_exercises] row {line_number} failed: exercise id missing after flush.")
                    continue

                synonyms = parse_list_field(read_first_value(row, ["synonyms", "synonym"]))
                for synonym in synonyms:
                    db.add(ExerciseSynonym(exercise_id=exercise.id, synonym=synonym))
                    inserted_synonyms += 1

                form_cues = parse_list_field(read_first_value(row, ["form_cues", "cues"]))
                for order_index, cue in enumerate(form_cues, start=1):
                    db.add(
                        ExerciseFormCue(
                            exercise_id=exercise.id,
                            type="cue",
                            content=cue,
                            order_index=order_index,
                        )
                    )
                    inserted_cues += 1

                common_mistakes = parse_list_field(read_first_value(row, ["common_mistakes", "mistakes"]))
                for order_index, mistake in enumerate(common_mistakes, start=1):
                    db.add(
                        ExerciseFormCue(
                            exercise_id=exercise.id,
                            type="mistake",
                            content=mistake,
                            order_index=order_index,
                        )
                    )
                    inserted_cues += 1

                substitutions = parse_list_field(read_first_value(row, ["substitutions", "substitutes"]))
                for priority, substitute_name in enumerate(substitutions, start=1):
                    substitute = exercise_map.get(substitute_name.lower())
                    if substitute is None or substitute.id is None:
                        failures += 1
                        print(
                            "[seed_exercises] "
                            f"row {line_number} substitution target missing: {substitute_name}"
                        )
                        continue
                    if substitute.id == exercise.id:
                        continue

                    db.add(
                        ExerciseSubstitution(
                            exercise_id=exercise.id,
                            substitute_exercise_id=substitute.id,
                            priority=priority,
                        )
                    )
                    inserted_substitutions += 1

            db.commit()
        except SQLAlchemyError as error:
            db.rollback()
            raise RuntimeError(f"Database seeding failed: {error}") from error

    print(f"exercises inserted: {inserted_exercises}")
    print(f"synonyms inserted: {inserted_synonyms}")
    print(f"form cues inserted: {inserted_cues}")
    print(f"substitutions inserted: {inserted_substitutions}")
    print(f"failures: {failures}")


if __name__ == "__main__":
    seed_exercises()

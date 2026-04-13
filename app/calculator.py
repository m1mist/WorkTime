from datetime import date, datetime, time, timedelta


def parse_hhmm(value: str) -> time:
    return datetime.strptime(value, "%H:%M").time()


def calculate_lunch_overlap_minutes(
    start_time: datetime,
    end_time: datetime,
    lunch_start: time,
    lunch_end: time,
) -> int:
    if end_time <= start_time:
        return 0

    total_overlap = 0.0
    day = start_time.date()
    last_day = end_time.date()

    while day <= last_day:
        lunch_start_dt = datetime.combine(day, lunch_start)
        lunch_end_dt = datetime.combine(day, lunch_end)
        overlap_start = max(start_time, lunch_start_dt)
        overlap_end = min(end_time, lunch_end_dt)
        if overlap_start < overlap_end:
            total_overlap += (overlap_end - overlap_start).total_seconds() / 60
        day = day + timedelta(days=1)

    return int(total_overlap)


def calculate_effective_minutes(
    start_time: datetime,
    end_time: datetime,
    lunch_start: time,
    lunch_end: time,
) -> int:
    total_minutes = int((end_time - start_time).total_seconds() // 60)
    overlap = calculate_lunch_overlap_minutes(start_time, end_time, lunch_start, lunch_end)
    return max(0, total_minutes - overlap)


def total_effective_minutes_for_records(
    records: list[dict],
    target_date: date,
    lunch_start: time,
    lunch_end: time,
) -> int:
    total = 0
    day_start = datetime.combine(target_date, time.min)
    day_end = datetime.combine(target_date, time.max)

    for record in records:
        start = max(day_start, record["start_time"])
        end = min(day_end, record["end_time"])
        if start < end:
            total += calculate_effective_minutes(start, end, lunch_start, lunch_end)
    return total

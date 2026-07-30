from datetime import datetime, timezone
from email.utils import parsedate_to_datetime


def calculate_posting_age_days(posted_date):
    if not posted_date:
        return None

    try:
        posted_date = str(posted_date).replace("Z", "+00:00")

        try:
            posted_dt = datetime.fromisoformat(posted_date)
        except ValueError:
            posted_dt = parsedate_to_datetime(posted_date)

        if posted_dt.tzinfo is None:
            posted_dt = posted_dt.replace(tzinfo=timezone.utc)

        now = datetime.now(timezone.utc)
        return max((now - posted_dt).days, 0)

    except Exception:
        return None


def get_freshness_status(age_days):
    if age_days is None:
        return "unknown"
    if age_days <= 3:
        return "very fresh"
    if age_days <= 7:
        return "fresh"
    if age_days <= 14:
        return "aging"
    return "probably stale"


def get_apply_urgency(age_days):
    if age_days is None:
        return "review manually"
    if age_days <= 3:
        return "apply today"
    if age_days <= 7:
        return "apply this week"
    if age_days <= 14:
        return "apply soon"
    return "low priority"

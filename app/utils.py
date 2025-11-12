from datetime import datetime, timezone
def utc_now():
    return datetime.now(tz=timezone.utc)

from datetime import datetime
import pytz

def utc_now():
    """
    Returns the current time in UTC.
    :return: UTC timestamp
    """
    return datetime.now().replace(tzinfo=pytz.UTC)
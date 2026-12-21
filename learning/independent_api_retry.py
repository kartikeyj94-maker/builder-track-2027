import time


def fetch_with_retry(fetch, max_attempts=3, sleep=None):
    """Call fetch(), retrying only on TimeoutError with exponential backoff."""
    if type(max_attempts) is not int or not 1 <= max_attempts <= 5:
        raise ValueError("max_attempts must be an integer between 1 and 5")

    if not callable(fetch):
        raise ValueError("fetch must be callable")

    if sleep is None:
        sleep = time.sleep

    for attempt in range(max_attempts):
        try:
            return fetch()
        except TimeoutError:
            if attempt == max_attempts - 1:
                raise
            sleep(2 ** attempt)
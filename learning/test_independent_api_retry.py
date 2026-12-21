from unittest.mock import Mock, call

import pytest

from independent_api_retry import fetch_with_retry


def test_first_attempt_succeeds():
    fetch = Mock(return_value="data")
    sleep = Mock()

    assert fetch_with_retry(fetch, sleep=sleep) == "data"
    fetch.assert_called_once_with()


def test_timeout_then_success():
    fetch = Mock(side_effect=[TimeoutError, "data"])
    sleep = Mock()

    assert fetch_with_retry(fetch, sleep=sleep) == "data"
    assert fetch.call_count == 2
    sleep.assert_called_once_with(1)


def test_two_timeouts_use_backoff_of_1_and_2():
    fetch = Mock(side_effect=[TimeoutError, TimeoutError, "data"])
    sleep = Mock()

    assert fetch_with_retry(fetch, sleep=sleep) == "data"
    assert fetch.call_count == 3
    assert sleep.call_args_list == [call(1), call(2)]


def test_all_attempts_exhausted_raises_timeout():
    fetch = Mock(side_effect=TimeoutError)
    sleep = Mock()

    with pytest.raises(TimeoutError):
        fetch_with_retry(fetch, max_attempts=3, sleep=sleep)

    assert fetch.call_count == 3
    assert sleep.call_args_list == [call(1), call(2)]


def test_backoff_doubles_up_to_five_attempts():
    fetch = Mock(side_effect=TimeoutError)
    sleep = Mock()

    with pytest.raises(TimeoutError):
        fetch_with_retry(fetch, max_attempts=5, sleep=sleep)

    assert fetch.call_count == 5
    assert sleep.call_args_list == [call(1), call(2), call(4), call(8)]


def test_unexpected_exception_is_not_retried():
    fetch = Mock(side_effect=ValueError("bad data"))
    sleep = Mock()

    with pytest.raises(ValueError):
        fetch_with_retry(fetch, sleep=sleep)

    fetch.assert_called_once_with()
    sleep.assert_not_called()


@pytest.mark.parametrize("attempts", [0, 6, -1, True, False, 2.0, "3", None])
def test_invalid_max_attempts_raise_value_error(attempts):
    fetch = Mock(return_value="data")

    with pytest.raises(ValueError):
        fetch_with_retry(fetch, max_attempts=attempts, sleep=Mock())

    fetch.assert_not_called()


def test_success_does_not_sleep():
    fetch = Mock(return_value="data")
    sleep = Mock()

    fetch_with_retry(fetch, sleep=sleep)

    sleep.assert_not_called()


def test_single_attempt_does_not_retry_or_sleep():
    fetch = Mock(side_effect=TimeoutError)
    sleep = Mock()

    with pytest.raises(TimeoutError):
        fetch_with_retry(fetch, max_attempts=1, sleep=sleep)

    fetch.assert_called_once_with()
    sleep.assert_not_called()
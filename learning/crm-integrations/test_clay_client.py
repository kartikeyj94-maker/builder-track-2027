
import json
import subprocess
from unittest.mock import patch

import pytest

from clay_client import (
    ClayClientError,
    run_clay_command,
    get_workspace,
    list_workbooks,
    list_tables,
    create_company_search,
    fetch_search_results
)


@patch("clay_client.subprocess.run")
def test_successful_command(mock_run):
    mock_run.return_value.stdout = '{"status": "ok"}'

    assert run_clay_command("whoami") == {"status": "ok"}

    mock_run.assert_called_once_with(
        ["clay", "whoami"],
        capture_output=True,
        text=True,
        check=True,
        timeout=30
    )


@patch("clay_client.subprocess.run")
def test_cli_not_installed(mock_run):
    mock_run.side_effect = FileNotFoundError()

    with pytest.raises(ClayClientError, match="not installed"):
        run_clay_command("whoami")


@patch("clay_client.subprocess.run")
def test_timeout(mock_run):
    mock_run.side_effect = subprocess.TimeoutExpired(
        cmd=["clay", "whoami"],
        timeout=30
    )

    with pytest.raises(ClayClientError, match="timed out"):
        run_clay_command("whoami")


@pytest.mark.parametrize(
    "exit_code, message",
    [
        (1, "quota exceeded"),
        (2, "Invalid Clay request"),
        (3, "authentication or permission"),
        (4, "rate limit"),
        (5, "network error"),
        (6, "resource not found"),
        (99, "Clay command failed")
    ]
)
@patch("clay_client.subprocess.run")
def test_cli_errors(mock_run, exit_code, message):
    mock_run.side_effect = subprocess.CalledProcessError(
        exit_code, ["clay", "whoami"]
    )

    with pytest.raises(ClayClientError, match=message):
        run_clay_command("whoami")


@patch("clay_client.subprocess.run")
def test_invalid_json(mock_run):
    mock_run.return_value.stdout = "Invalid response"

    with pytest.raises(ClayClientError, match="invalid JSON"):
        run_clay_command("whoami")


@patch("clay_client.subprocess.run")
def test_unexpected_response(mock_run):
    mock_run.return_value.stdout = "[]"

    with pytest.raises(ClayClientError, match="Unexpected"):
        run_clay_command("whoami")


@patch("clay_client.run_clay_command")
def test_get_workspace(mock_command):
    mock_command.return_value = {
        "workspace": {"id": "123", "name": "Test Workspace"}
    }

    assert get_workspace()["name"] == "Test Workspace"
    mock_command.assert_called_once_with("whoami")


@patch("clay_client.run_clay_command")
def test_list_workbooks(mock_command):
    mock_command.return_value = {
        "data": [{"name": "Test Workbook"}]
    }

    assert len(list_workbooks()["data"]) == 1
    mock_command.assert_called_once_with("workbooks", "list")


@patch("clay_client.run_clay_command")
def test_list_tables(mock_command):
    mock_command.return_value = {"data": []}

    assert list_tables()["data"] == []
    mock_command.assert_called_once_with("tables", "list")


@patch("clay_client.run_clay_command")
def test_create_company_search(mock_command):
    mock_command.return_value = {"searchId": "search_test"}

    query = "select from companies limit 3"

    assert create_company_search(query) == "search_test"

    mock_command.assert_called_once_with(
        "searches", "query-mode", "create", "--query", query
    )


@patch("clay_client.run_clay_command")
def test_fetch_search_results(mock_command):
    mock_command.return_value = {
        "data": [{"name": "Test SaaS"}],
        "hasMore": False
    }

    result = fetch_search_results("search_test", limit=3)

    assert len(result["data"]) == 1

    mock_command.assert_called_once_with(
        "searches", "query-mode", "run",
        "search_test", "--limit", "3"
    )


@pytest.mark.parametrize("limit", [0, -1, 51, True, 2.5, "3"])
@patch("clay_client.run_clay_command")
def test_invalid_search_limit(mock_command, limit):
    with pytest.raises(ValueError):
        fetch_search_results("search_test", limit)

    mock_command.assert_not_called()

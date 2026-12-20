"""Тести матеріалів TaskFlow (план уроку 33): чекер контракту api_contract.py і стенд demo_api.py."""
import json
import urllib.error
import urllib.request

import pytest

import demo_api
from api_contract import CONTRACT, SMELLS, check, endpoint

# Канонічний контракт TaskFlow, яким закінчується урок (блок 5 плану).
FINAL = [
    endpoint("POST", "/auth/register", summary="Create an account.",
             statuses=(201, 400, 409, 422), request_body=True),
    endpoint("POST", "/auth/login", summary="Exchange email and password for an access token.",
             statuses=(200, 400, 401, 429), request_body=True),
    *CONTRACT,
    endpoint("POST", "/projects", summary="Create a project owned by the caller.",
             statuses=(201, 400, 401, 409, 422), headers=("Location",), request_body=True),
    endpoint("GET", "/projects/{project_id}", summary="Read one project.", statuses=(200, 401, 403, 404)),
    endpoint("PATCH", "/projects/{project_id}", summary="Change some fields of a project.",
             statuses=(200, 400, 401, 403, 404, 422), request_body=True),
    endpoint("DELETE", "/projects/{project_id}", summary="Delete a project and its tasks.",
             statuses=(204, 401, 403, 404), response_body=False),
    endpoint("GET", "/projects/{project_id}/tasks", summary="List a project's tasks, filtered and paginated.",
             statuses=(200, 400, 401, 403, 404), query=("status", "assignee_id", "page"),
             default_sort="-created_at,id"),
    endpoint("POST", "/projects/{project_id}/tasks", summary="Create a task in a project.",
             statuses=(201, 400, 401, 403, 404, 422), headers=("Location",), request_body=True),
    endpoint("GET", "/tasks/{task_id}", summary="Read one task.", statuses=(200, 401, 403, 404)),
    endpoint("PATCH", "/tasks/{task_id}", summary="Change some fields of a task.",
             statuses=(200, 400, 401, 403, 404, 422), request_body=True),
    endpoint("DELETE", "/tasks/{task_id}", summary="Delete a task.",
             statuses=(204, 401, 403, 404), response_body=False),
    endpoint("GET", "/tasks/{task_id}/comments", summary="List the comments on a task, oldest first.",
             statuses=(200, 400, 401, 403, 404), query=("page",), default_sort="created_at,id"),
    endpoint("POST", "/tasks/{task_id}/comments", summary="Add a comment to a task.",
             statuses=(201, 400, 401, 403, 404, 422), headers=("Location",), request_body=True),
]


def test_starting_contract_is_clean():
    assert check(CONTRACT) == ([], [])


def test_smells_give_sixteen_problems():
    notes, problems = check(SMELLS)
    assert notes == [] and len(problems) == 16


def test_final_contract_is_clean_with_two_rpc_notes():
    notes, problems = check(FINAL)
    assert len(FINAL) == 14 and problems == [] and len(notes) == 2


def test_sort_without_tiebreaker_is_reported():
    ep = endpoint("GET", "/tasks", summary="List.", statuses=(200, 400), query=("page",), default_sort="-priority")
    assert "append ',id'" in check([ep])[1][0]


# ---------------------------------------------------------------- стенд

@pytest.fixture
def base():
    demo_api.STORE.__init__()                          # чистий стан на кожен тест
    url, server = demo_api.start_server(port=0)
    yield url
    server.shutdown()


def call(method, url, body=None):
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(url, data=data, method=method, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            raw = response.read()
            return response.status, dict(response.headers), json.loads(raw) if raw else None
    except urllib.error.HTTPError as error:
        raw = error.read()
        return error.code, dict(error.headers), json.loads(raw) if raw else None


def test_repeated_post_creates_two_projects(base):
    body = {"name": "Website relaunch", "slug": "website-relaunch"}
    first, second = call("POST", f"{base}/projects", body), call("POST", f"{base}/projects", body)
    assert (first[0], first[1]["Location"]) == (201, "/projects/1")
    assert (second[0], second[1]["Location"]) == (201, "/projects/2")
    assert call("GET", f"{base}/projects")[2]["count"] == 2


def test_put_blanks_slug_patch_does_not(base):
    call("POST", f"{base}/projects", {"name": "Website relaunch", "slug": "website-relaunch"})
    assert call("PUT", f"{base}/projects/1", {"name": "Website relaunch v2"})[2]["slug"] is None
    assert call("PATCH", f"{base}/projects/1", {"slug": "website-relaunch"})[2] == {
        "id": 1, "name": "Website relaunch v2", "slug": "website-relaunch"}


def test_delete_twice_and_status_codes(base):
    call("POST", f"{base}/projects", {"name": "A"})
    assert call("DELETE", f"{base}/projects/1")[0] == 204
    assert call("DELETE", f"{base}/projects/1")[0] == 404
    status, headers, _ = call("DELETE", f"{base}/projects")
    assert (status, headers["Allow"]) == (405, "GET, POST")
    assert call("POST", f"{base}/projects", {"name": 42, "colour": "red"})[0] == 422

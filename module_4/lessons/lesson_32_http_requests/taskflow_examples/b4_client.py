# Block 4 — client.py: transport / 4xx / 5xx as two exception classes
import os
import httpx

BASE = "http://127.0.0.1:8029"
HEADERS = {"Authorization": f"Bearer {os.environ['TASKFLOW_TOKEN']}"}


class TaskFlowUnavailable(Exception):
    """We never reached TaskFlow, or TaskFlow itself is broken. Retrying may help."""


class TaskFlowRejected(Exception):
    """TaskFlow answered, and the answer is no. Retrying will not help."""


def get_tasks(client, project_id, **params):
    try:
        response = client.get(f"/projects/{project_id}/tasks", params=params)
    except httpx.TimeoutException as exc:
        raise TaskFlowUnavailable(f"TaskFlow did not answer in time: {exc!r}") from exc
    except httpx.TransportError as exc:
        raise TaskFlowUnavailable(f"TaskFlow is unreachable: {exc!r}") from exc

    if response.status_code >= 500:
        raise TaskFlowUnavailable(f"TaskFlow answered {response.status_code}")
    if response.status_code >= 400:
        raise TaskFlowRejected(f"{response.status_code}: {response.text[:80]}")
    return response.json()


if __name__ == "__main__":
    with httpx.Client(base_url=BASE, headers=HEADERS, timeout=5) as client:
        print(get_tasks(client, 1, status="todo")["count"], "todo tasks in project 1")
        for project_id in (999,):
            try:
                get_tasks(client, project_id)
            except (TaskFlowRejected, TaskFlowUnavailable) as exc:
                print(type(exc).__name__, exc)

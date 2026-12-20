"""TaskFlow API contract as plain Python data, plus a check of the REST rules from lesson 33.

No framework, no server: an endpoint is a dict, a rule is a function that looks at one endpoint
and returns a list of complaints. Run it after every change:

    python api_contract.py

Today you add endpoints to CONTRACT (below the line "# Add below this line") until the report says
"14 endpoint(s), 0 problem(s)". The DRF lesson starts from this file, the FastAPI lessons too.
"""
import re

METHODS = ("GET", "POST", "PUT", "PATCH", "DELETE")
SAFE_METHODS = ("GET",)
WRITE_METHODS = ("POST", "PUT", "PATCH", "DELETE")
KNOWN_STATUSES = {
    200: "OK", 201: "Created", 202: "Accepted", 204: "No Content",
    301: "Moved Permanently", 304: "Not Modified",
    400: "Bad Request", 401: "Unauthorized", 403: "Forbidden", 404: "Not Found",
    405: "Method Not Allowed", 409: "Conflict", 410: "Gone", 412: "Precondition Failed",
    415: "Unsupported Media Type", 422: "Unprocessable Content", 429: "Too Many Requests",
    500: "Internal Server Error", 503: "Service Unavailable",
}
# A verb at the start of a path segment: "getTasks", "delete", "filter_telegrams".
VERBS = ("get", "create", "update", "delete", "remove", "add", "fetch", "list", "set", "show",
         "make", "do", "filter", "download", "upload", "assign", "close", "change", "edit", "save")
PAGINATION_PARAMETERS = ("page", "cursor", "offset")

# Endpoints that are procedures, not resources, and are accepted as such -- written down, not hidden.
RPC_EXCEPTIONS = {
    ("POST", "/auth/register"): "authentication is a procedure, not a resource",
    ("POST", "/auth/login"): "authentication is a procedure, not a resource",
}


def endpoint(
    method,
    path,
    summary,
    statuses,
    query=(),
    headers=(),
    request_body=False,
    response_body=True,
    default_sort=None,
    reports_errors_in_body=False,
):
    """Describe one endpoint of the contract. Nothing runs here: it is data."""
    return {
        "method": method,
        "path": path,
        "summary": summary,
        "statuses": tuple(statuses),
        "query": tuple(query),
        "headers": tuple(headers),
        "request_body": request_body,
        "response_body": response_body,
        "default_sort": default_sort,
        "reports_errors_in_body": reports_errors_in_body,
    }


# ---------------------------------------------------------------- helpers

def segments(path):
    return [part for part in path.split("/") if part]


def is_parameter(segment):
    return segment.startswith("{") and segment.endswith("}")


def successes(ep):
    return [code for code in ep["statuses"] if 200 <= code < 300]


def is_rpc_exception(ep):
    return (ep["method"], ep["path"]) in RPC_EXCEPTIONS


# ---------------------------------------------------------------- rules
# Each rule takes one endpoint and returns a list of problems (strings). An empty list means "holds".

def rule_method_is_known(ep):
    if ep["method"] not in METHODS:
        return [f"method {ep['method']!r} is not one of {', '.join(METHODS)}"]
    return []


def rule_summary_exists(ep):
    if not ep["summary"].strip():
        return ["has no summary; a reader of the contract must know what the endpoint is for"]
    return []


def rule_path_shape(ep):
    path = ep["path"]
    if not path.startswith("/"):
        return ["path must start with '/'"]
    if path != "/" and path.endswith("/"):
        return ["path must not end with '/'"]
    problems = []
    for segment in segments(path):
        if is_parameter(segment):
            if not re.fullmatch(r"\{[a-z][a-z0-9_]*\}", segment):
                problems.append(f"parameter {segment!r} must be snake_case")
        elif segment != segment.lower():
            problems.append(f"segment {segment!r} must be lowercase")
        elif not re.fullmatch(r"[a-z][a-z0-9-]*", segment):
            problems.append(f"segment {segment!r} may hold only lowercase letters, digits and '-'")
    return problems


def rule_no_verbs_in_path(ep):
    if is_rpc_exception(ep):
        return []
    problems = []
    for segment in segments(ep["path"]):
        if is_parameter(segment):
            continue
        for verb in VERBS:
            rest = segment[len(verb):]
            if segment.lower().startswith(verb) and (rest == "" or rest[0].isupper() or rest[0] in "_-"):
                problems.append(f"segment {segment!r} starts with the verb {verb!r}; "
                                "the method already says what happens, the path says to what")
                break
    return problems


def rule_collections_are_plural(ep):
    if is_rpc_exception(ep):
        return []
    return [f"segment {segment!r} is singular; a collection is a plural noun"
            for segment in segments(ep["path"])
            if not is_parameter(segment) and not segment.endswith("s")]


def rule_parameter_belongs_to_its_collection(ep):
    problems = []
    parts = segments(ep["path"])
    for i, segment in enumerate(parts):
        if not is_parameter(segment):
            continue
        name = segment[1:-1]
        if not name.endswith("_id"):
            continue
        collection = name[:-3] + "s"
        before = parts[i - 1] if i > 0 else None
        if before != collection:
            where = f"/{before}" if before and not is_parameter(before) else "nothing"
            problems.append(f"parameter {segment!r} must follow /{collection}, not {where}")
    return problems


def rule_statuses_are_known(ep):
    return [f"status {code} is not one this contract knows" for code in ep["statuses"]
            if code not in KNOWN_STATUSES]


def rule_exactly_one_success(ep):
    found = successes(ep)
    if len(found) != 1:
        return [f"declares {len(found)} success statuses; an endpoint succeeds in exactly one way"]
    return []


def rule_body_matches_status(ep):
    found = successes(ep)
    problems = []
    if ep["response_body"]:
        if found and not set(found) & {200, 201, 202}:
            problems.append("claims a response body but declares neither 200 nor 201")
        if 204 in found:
            problems.append("204 No Content cannot carry a body; set response_body=False")
    elif set(found) & {200, 201}:
        problems.append(f"declares no response body but answers {found[0]}; "
                        "a success without a body is 204")
    return problems


def rule_created_has_location(ep):
    if is_rpc_exception(ep):
        return []
    if 201 in ep["statuses"] and "Location" not in ep["headers"]:
        return ["answers 201 but declares no Location header; "
                "the client should not have to guess where the new resource lives"]
    return []


def rule_post_creates(ep):
    if ep["method"] != "POST" or is_rpc_exception(ep):
        return []
    found = successes(ep)
    if 201 not in found and 202 not in found:
        got = found[0] if found else "nothing"
        return [f"POST creates a resource, so it should answer 201, not {got}"]
    return []


def rule_request_body_matches_method(ep):
    if ep["method"] in ("GET", "DELETE") and ep["request_body"]:
        return [f"{ep['method']} must not carry a request body"]
    if ep["method"] in ("PUT", "PATCH") and not ep["request_body"]:
        return [f"{ep['method']} changes a resource, so it needs a request body"]
    return []


def rule_safe_method_does_not_write(ep):
    if ep["method"] not in SAFE_METHODS:
        return []
    written = [code for code in ep["statuses"] if code in (201, 202, 204)]
    problems = [f"{ep['method']} is safe but declares {code}; a read creates and deletes nothing"
                for code in written]
    if "Location" in ep["headers"]:
        problems.append(f"{ep['method']} is safe but declares a Location header")
    return problems


def rule_mutation_declares_failure(ep):
    if ep["method"] in WRITE_METHODS and not any(400 <= code < 500 for code in ep["statuses"]):
        return ["writes but declares no 4xx; every write can be refused"]
    return []


def rule_addressed_resource_can_be_missing(ep):
    if any(is_parameter(s) for s in segments(ep["path"])) and 404 not in ep["statuses"]:
        return ["addresses a resource by id but never declares 404"]
    return []


def rule_errors_use_status_codes(ep):
    if ep["reports_errors_in_body"]:
        return ["reports errors as 200 with an error field; "
                "a client cannot tell that apart from success without parsing the body"]
    return []


def rule_query_parameters_are_snake_case(ep):
    return [f"query parameter {name!r} must be snake_case" for name in ep["query"]
            if not re.fullmatch(r"[a-z][a-z0-9_]*", name)]


def rule_pagination_needs_a_stable_sort(ep):
    if not any(name in PAGINATION_PARAMETERS for name in ep["query"]):
        return []
    sort = ep["default_sort"]
    if not sort:
        return ["is paginated but has no default_sort; "
                "without a total order the same row can appear on two pages and another on none"]
    last = sort.split(",")[-1].strip().lstrip("-")
    if last != "id":
        return [f"default_sort {sort!r} does not end in a unique tiebreaker; "
                "append ',id' so rows with equal values keep a fixed order"]
    return []


RULES = (
    rule_method_is_known,
    rule_summary_exists,
    rule_path_shape,
    rule_no_verbs_in_path,
    rule_collections_are_plural,
    rule_parameter_belongs_to_its_collection,
    rule_statuses_are_known,
    rule_exactly_one_success,
    rule_body_matches_status,
    rule_created_has_location,
    rule_post_creates,
    rule_request_body_matches_method,
    rule_safe_method_does_not_write,
    rule_mutation_declares_failure,
    rule_addressed_resource_can_be_missing,
    rule_errors_use_status_codes,
    rule_query_parameters_are_snake_case,
    rule_pagination_needs_a_stable_sort,
)


def check(endpoints):
    """Return (notes, problems): lists of 'METHOD /path: text' lines."""
    notes, problems = [], []
    for ep in endpoints:
        name = f"{ep['method']} {ep['path']}"
        if is_rpc_exception(ep):
            notes.append(f"{name}: accepted RPC exception -- {RPC_EXCEPTIONS[(ep['method'], ep['path'])]}")
        for rule in RULES:
            problems += [f"{name}: {text}" for text in rule(ep)]
    return notes, problems


def report(title, endpoints):
    notes, problems = check(endpoints)
    lines = [f"=== {title}: {len(endpoints)} endpoint(s), {len(problems)} problem(s)"]
    lines += [f"  note  {line}" for line in notes]
    lines += [f"  FAIL  {line}" for line in problems]
    if not problems:
        lines.append("  OK    every rule holds")
    return "\n".join(lines)


# ---------------------------------------------------------------- designs from the wild
# Real patterns from real codebases. The checker should complain about every one of them.

SMELLS = [
    endpoint("POST", "/getTasks",
             summary="Return the tasks of the current user.",
             statuses=(200,), request_body=True),
    endpoint("POST", "/tasks/{task_id}/delete",
             summary="Delete a task.",
             statuses=(200,)),
    endpoint("GET", "/task/{task_id}",
             summary="Read one task.",
             statuses=(200,)),
    endpoint("POST", "/projects",
             summary="Create a project; errors come back as {'error': ...}.",
             statuses=(200,), request_body=True, reports_errors_in_body=True),
    endpoint("GET", "/projects/{project_id}/tasks",
             summary="List a project's tasks, page by page.",
             statuses=(200, 404), query=("page",)),
]


# ---------------------------------------------------------------- the TaskFlow contract

CONTRACT = [
    endpoint(
        "GET", "/projects",
        summary="List the projects the caller owns.",
        statuses=(200, 401),
    ),
    # Add below this line
]


if __name__ == "__main__":
    print(report("TaskFlow contract", CONTRACT))
    print()
    print(report("Designs from the wild", SMELLS))

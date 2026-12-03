from django.http import JsonResponse
from django.views.decorators import http
from django.views.decorators.csrf import csrf_exempt
from .models import Reporter,Issue,CriticalIssue,LowPriorityIssue
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent / "files"
REPORTERS_FILE = BASE / "reporters.json"
ISSUES_FILE = BASE / "issues.json"


def get_reporters():
    with open(REPORTERS_FILE, 'r') as file:
        content = file.read()
        return json.loads(content)


def post_reporters(reporter):
    data = get_reporters()
    data.append(reporter)
    with open(REPORTERS_FILE, 'w') as file:
        json.dump(data, file, indent=2)
        return data


@csrf_exempt
@http.require_http_methods(["GET", "POST"])
def reporters_api(req):
    if req.method == "GET":
        reporters = get_reporters()
        reporter_id = req.GET.get("id")
        if reporter_id is None:
            return JsonResponse(reporters, safe=False)

        for r in reporters:
            if str(r["id"]) == reporter_id:
                return JsonResponse(r)

        return JsonResponse({"error": f"Reporter not found"}, status=404)

    try:
        body = json.loads(req.body)
        reporter = Reporter(**body)
        reporter.validate()
    except (json.JSONDecodeError, TypeError, ValueError) as e:
        return JsonResponse({"error": str(e)}, status=400)

    post_reporters(reporter.to_dict())
    return JsonResponse(reporter.to_dict(), status=201)


def get_issues():
    with open(ISSUES_FILE, 'r') as file:
        content = file.read()
        return json.loads(content)


def post_issues(issue):
    data = get_issues()
    data.append(issue)
    with open(ISSUES_FILE, 'w') as file:
        json.dump(data, file, indent=2)
        return data


@csrf_exempt
@http.require_http_methods(["GET", "POST"])
def issues_api(req):
    if req.method == "GET":
        issues = get_issues()
        issue_id = req.GET.get("id")
        status = req.GET.get("status")

        if status is not None:
            filtered = [i for i in issues if i["status"] == status]
            return JsonResponse(filtered, safe=False)

        if issue_id is None:
            return JsonResponse(issues, safe=False)

        for r in issues:
            if str(r["id"]) == issue_id:
                return JsonResponse(r)

        return JsonResponse({"error": f"Issue not found"}, status=404)

    try:
        body = json.loads(req.body)
        priority = body.get("priority")
        if priority == "critical":
            issue = CriticalIssue(**body)
        elif priority == "low":
            issue = LowPriorityIssue(**body)
        else:
            issue = Issue(**body)
        issue.validate()
    except (json.JSONDecodeError, TypeError, ValueError) as e:
        return JsonResponse({"error": str(e)}, status=400)

    post_issues(issue.to_dict())
    response_data = issue.to_dict()
    response_data["message"] = issue.describe()
    return JsonResponse(response_data, status=201)

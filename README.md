# DevTrack

A minimal backend API for tracking engineering issues. Engineers register as reporters, file bugs, set priorities, and track status, like a stripped-down GitHub Issues.

Built with Django, using plain Python classes (OOP) for the data model and JSON files for storage.

## Tech stack

- Python 3.12
- Django 6.1
- JSON files for storage (`reporters.json`, `issues.json`)

## Project structure

```
devtrack/
├── manage.py
├── requirements.txt
└── devtrack/
    ├── settings.py
    ├── urls.py              # project URLs, includes issues.urls under /api/
    ├── files/
    │   ├── reporters.json   # reporter data
    │   └── issues.json      # issue data
    └── issues/
        ├── models.py        # OOP classes: BaseEntity, Reporter, Issue, subclasses
        ├── views.py         # API views
        └── urls.py          # app URLs
```

## How to run

```bash
# 1. Clone the repository
git clone <your-repo-url>
cd devtrack

# 2. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Start the server
python manage.py runserver
```

The API is now available at `http://127.0.0.1:8000/api/`.

> **Testing with Postman on the web:** the Cloud Agent cannot reach `localhost`. Switch to the **Desktop Agent** or use the Postman desktop app.

## Data model

### Reporter
| Field | Type | Description |
|---|---|---|
| `id` | int | Unique ID |
| `name` | string | Full name (required) |
| `email` | string | Contact email (must contain `@`) |
| `team` | string | e.g. backend, frontend, devops |

### Issue
| Field | Type | Description |
|---|---|---|
| `id` | int | Unique ID |
| `title` | string | Short summary (required) |
| `description` | string | Full details |
| `status` | string | One of `open`, `in_progress`, `resolved`, `closed` |
| `priority` | string | One of `low`, `medium`, `high`, `critical` |
| `reporter_id` | int | ID of the reporter who filed the issue |
| `created_at` | string | Optional. Set automatically to the current time if not sent |

**Relationship:** one reporter can file many issues (1:many). Each issue stores `reporter_id`.

## OOP design

All classes are in `devtrack/issues/models.py`.

- **`BaseEntity`** is an abstract base class with an abstract `validate()` method and a shared `to_dict()` method.
- **`Reporter`** and **`Issue`** inherit from `BaseEntity` and implement their own `validate()`.
- **`CriticalIssue`** and **`LowPriorityIssue`** inherit from `Issue` and override `describe()`.

| Priority | Class used | `describe()` output |
|---|---|---|
| critical | `CriticalIssue` | `[URGENT] <title> — needs immediate attention` |
| low | `LowPriorityIssue` | `<title> — low priority, handle when free` |
| medium / high | `Issue` | `<title> [<priority>]` |

## API endpoints

Base URL: `http://127.0.0.1:8000/api`

### Reporters

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/reporters/` | Create a new reporter |
| GET | `/api/reporters/` | Get all reporters |
| GET | `/api/reporters/?id=1` | Get a single reporter by ID |

**POST `/api/reporters/`**

Request:
```json
{
  "id": 1,
  "name": "Asha",
  "email": "asha@x.com",
  "team": "backend"
}
```

Response, `201 Created`:
```json
{
  "id": 1,
  "name": "Asha",
  "email": "asha@x.com",
  "team": "backend"
}
```

### Issues

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/issues/` | Create a new issue |
| GET | `/api/issues/` | Get all issues |
| GET | `/api/issues/?id=1` | Get a single issue by ID |
| GET | `/api/issues/?status=open` | Get all issues with a given status |

**POST `/api/issues/`**

Request:
```json
{
  "id": 1,
  "title": "Login button not working on mobile",
  "description": "Users on iOS 17 cannot tap the login button",
  "status": "open",
  "priority": "critical",
  "reporter_id": 1
}
```

Response, `201 Created`:
```json
{
  "id": 1,
  "title": "Login button not working on mobile",
  "description": "Users on iOS 17 cannot tap the login button",
  "status": "open",
  "priority": "critical",
  "reporter_id": 1,
  "created_at": "2026-12-02 15:54:07.752980",
  "message": "[URGENT] Login button not working on mobile — needs immediate attention"
}
```

### Error responses

| Status | When | Example |
|---|---|---|
| `400 Bad Request` | Validation fails, a field is missing, or the JSON is invalid | `{"error": "Title cannot be empty"}` |
| `404 Not Found` | No record matches `?id=` | `{"error": "Issue not found"}` |
| `405 Method Not Allowed` | Any method other than GET or POST | |

## Screenshots

### Success: POST /api/issues/ (201 Created)
![Create issue success](screenshots/post-issue-success.png)

### Failure: POST /api/issues/ with an empty title (400 Bad Request)
![Create issue validation error](screenshots/post-issue-400.png)

### Failure: GET /api/issues/?id=999 (404 Not Found)
![Issue not found](screenshots/get-issue-404.png)

## Design decision

**The issue class is chosen by priority, and the message logic lives in that class.**

In `POST /api/issues/`, the view creates a `CriticalIssue`, a `LowPriorityIssue`, or a plain `Issue` based on the `priority` field, then calls `issue.describe()` to build the `message`.

**Why:** the view never needs to know how each priority's message is worded. It only calls `describe()`, and each class gives its own answer (method overriding). Adding a new behaviour, such as an `[ESCALATE]` message for `high`, means adding one subclass and one branch, without touching the message code in the view. Because all subclasses inherit `__init__`, `validate()`, and `to_dict()` from `Issue` and `BaseEntity`, validation and serialization stay in one place for every type of issue.

## Notes

- The `issues` app lives inside the inner `devtrack/` package (`devtrack/issues/`), so it is registered as `devtrack.issues` in `INSTALLED_APPS`.
- Data is stored in JSON files instead of a database, so no migrations are needed.
- The `message` field is returned in the response only. It is not saved to `issues.json`.

def format_improvement_issue(raw_request: str, priority: str) -> dict:
    title = raw_request.strip().split(".")[0][:80] or "Improve jungle quiz platform"
    return {
        "title": title,
        "description": raw_request.strip(),
        "priority": priority,
        "scope": ["frontend", "backend"],
        "screen_changes": ["Update affected screens with concise English UI copy."],
        "api_changes": ["Add or adjust endpoints only when the requested workflow needs persistence."],
        "acceptance_criteria": [
            "Admin can understand the requested improvement from the saved spec.",
            "The change is testable through a clear user or admin workflow.",
        ],
    }

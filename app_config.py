APP_EDITION = "ai"
FEATURE_AI = True
EDITION_LABEL = "AI"


def display_title(base_title: str) -> str:
    title = base_title.strip()
    if title.endswith(EDITION_LABEL):
        return title
    return f"{title} {EDITION_LABEL}"

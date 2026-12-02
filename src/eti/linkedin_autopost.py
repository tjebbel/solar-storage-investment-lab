"""Publish the dated LinkedIn drafts in the project plan on weekday mornings."""

from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import fcntl
import json
import os
import plistlib
import re
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
PLAN_PATH = ROOT / "docs" / "PLAN_WEEK_EN_LINKEDIN.md"
LAUNCHD_LABEL = "com.tjebbel.solar-storage-investment-lab.linkedin"
API_URL = "https://api.linkedin.com/rest/posts"
DEFAULT_API_VERSION = "202611"
MONTHS = {
    "Jan": 1,
    "Feb": 2,
    "Mar": 3,
    "Apr": 4,
    "May": 5,
    "Jun": 6,
    "Jul": 7,
    "Aug": 8,
    "Sep": 9,
    "Oct": 10,
    "Nov": 11,
    "Dec": 12,
}
HEADING = re.compile(
    r"^\*\*Day (?P<day>\d+) "
    r"\((?P<weekday>Mon|Tue|Wed|Thu|Fri|Sat|Sun) "
    r"(?P<day_of_month>\d{1,2}) (?P<month>[A-Z][a-z]{2})\) "
    r"— (?P<title>.+)\*\*$",
    re.MULTILINE,
)


def load_dotenv(path: Path = ROOT / ".env") -> None:
    if not path.is_file():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key, value = key.strip(), value.strip()
        if value[:1] == value[-1:] and value[:1] in {"'", '"'}:
            value = value[1:-1]
        if key and key not in os.environ:
            os.environ[key] = value


def parse_plan(text: str, plan_year: int) -> list[dict[str, Any]]:
    headings = list(HEADING.finditer(text))
    posts: list[dict[str, Any]] = []
    year = plan_year
    previous_month = 0

    for index, match in enumerate(headings):
        month = MONTHS.get(match.group("month"))
        if month is None:
            continue
        if previous_month and month < previous_month and previous_month - month > 6:
            year += 1
        previous_month = month

        planned_on = dt.date(year, month, int(match.group("day_of_month")))
        if planned_on.strftime("%a") != match.group("weekday"):
            continue

        end = headings[index + 1].start() if index + 1 < len(headings) else len(text)
        body = text[match.end() : end]
        paragraphs = [
            line.strip()[1:].strip()
            for line in body.splitlines()
            if line.strip().startswith(">") and line.strip()[1:].strip()
        ]
        copy = "\n\n".join(paragraphs).strip()
        if not copy or "..." in copy or "…" in copy:
            continue
        if re.search(r"\((?:figures|data|numbers) after\b", copy, re.IGNORECASE):
            continue

        day = int(match.group("day"))
        posts.append(
            {
                "id": f"day-{day:02d}-{planned_on.isoformat()}",
                "day": day,
                "planned_on": planned_on.isoformat(),
                "title": match.group("title").strip(),
                "text": copy,
            }
        )
    return posts


def default_state_path() -> Path:
    configured = os.environ.get("LINKEDIN_STATE_PATH")
    if configured:
        return Path(configured).expanduser()
    return (
        Path.home()
        / "Library"
        / "Application Support"
        / "solar-storage-investment-lab"
        / "linkedin_state.json"
    )


def save_state(path: Path, state: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=path.parent, delete=False
    ) as temporary:
        json.dump(state, temporary, ensure_ascii=False, indent=2)
        temporary.write("\n")
        temp_path = Path(temporary.name)
    temp_path.replace(path)


def load_or_create_state(path: Path, today: dt.date) -> dict[str, Any]:
    if path.exists():
        state = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(state.get("queue"), list) or not isinstance(
            state.get("published"), dict
        ):
            raise ValueError(f"Invalid LinkedIn state file: {path}")
        return state

    plan_year = int(os.environ.get("LINKEDIN_PLAN_YEAR", "2026"))
    posts = parse_plan(PLAN_PATH.read_text(encoding="utf-8"), plan_year)
    queue = [post for post in posts if post["planned_on"] >= today.isoformat()]
    state = {"queue": queue, "published": {}, "in_flight": None}
    save_state(path, state)
    return state


@contextlib.contextmanager
def state_lock(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    lock_path = path.with_suffix(path.suffix + ".lock")
    with lock_path.open("a", encoding="utf-8") as lock_file:
        try:
            fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise RuntimeError("Another LinkedIn publisher process is running.") from error
        try:
            yield
        finally:
            fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)


def credentials() -> tuple[str, str, str]:
    token = os.environ.get("LINKEDIN_ACCESS_TOKEN", "").strip()
    author = os.environ.get("LINKEDIN_AUTHOR_URN", "").strip()
    version = os.environ.get("LINKEDIN_API_VERSION", DEFAULT_API_VERSION).strip()
    if not token:
        raise ValueError("Set LINKEDIN_ACCESS_TOKEN in the local .env file.")
    if not re.fullmatch(r"urn:li:person:\d+", author):
        raise ValueError("LINKEDIN_AUTHOR_URN must be urn:li:person:<member-id>.")
    if not re.fullmatch(r"\d{6}", version):
        raise ValueError("LINKEDIN_API_VERSION must use the YYYYMM format.")
    return token, author, version


def linkedin_post(
    text: str, token: str, author: str, version: str
) -> tuple[int, str]:
    payload = {
        "author": author,
        "commentary": text,
        "visibility": "PUBLIC",
        "distribution": {
            "feedDistribution": "MAIN_FEED",
            "targetEntities": [],
            "thirdPartyDistributionChannels": [],
        },
        "lifecycleState": "PUBLISHED",
        "isReshareDisabledByAuthor": False,
    }
    request = urllib.request.Request(
        API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Linkedin-Version": version,
            "X-Restli-Protocol-Version": "2.0.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        body = response.read().decode("utf-8", errors="replace")
        post_urn = response.headers.get("x-restli-id", "")
        if not post_urn and body:
            parsed = json.loads(body)
            post_urn = str(parsed.get("id", ""))
        return response.status, post_urn


def publish_due(
    state_path: Path,
    token: str,
    author: str,
    version: str,
    now: dt.datetime | None = None,
) -> str:
    now = now or dt.datetime.now().astimezone()
    today = now.date()
    if today.weekday() >= 5:
        return "Weekend: no post scheduled."
    if now.time() < dt.time(8, 30):
        return "Before 08:30 local time: no post sent."

    with state_lock(state_path):
        state = load_or_create_state(state_path, today)
        if state.get("in_flight"):
            item = state["in_flight"]
            raise RuntimeError(
                f"Post {item['post_id']} has an uncertain result. Verify LinkedIn, "
                "then use --resolve-uncertain posted or --resolve-uncertain retry."
            )
        if any(
            item.get("published_on") == today.isoformat()
            for item in state["published"].values()
        ):
            return f"A post is already recorded for {today.isoformat()}."

        post = next(
            (
                item
                for item in state["queue"]
                if item["id"] not in state["published"]
            ),
            None,
        )
        if post is None:
            return "No complete future-dated drafts remain in the plan."

        state["in_flight"] = {
            "post_id": post["id"],
            "attempted_on": today.isoformat(),
        }
        save_state(state_path, state)

        try:
            status, post_urn = linkedin_post(post["text"], token, author, version)
        except urllib.error.HTTPError as error:
            detail = error.read().decode("utf-8", errors="replace")[:500]
            if error.code >= 500:
                raise RuntimeError(
                    f"LinkedIn returned HTTP {error.code}; the post result may be "
                    f"ambiguous: {detail}"
                ) from error
            state["in_flight"] = None
            save_state(state_path, state)
            raise RuntimeError(
                f"LinkedIn returned HTTP {error.code}: {detail}"
            ) from error
        except urllib.error.URLError as error:
            raise RuntimeError(
                "LinkedIn's response could not be confirmed; the post may have "
                "succeeded. Verify LinkedIn before resolving the uncertain send."
            ) from error

        state["published"][post["id"]] = {
            "published_on": today.isoformat(),
            "linkedin_urn": post_urn,
            "http_status": status,
        }
        state["in_flight"] = None
        save_state(state_path, state)
        return f"Published day {post['day']}: {post['title']} ({post_urn or 'URN unavailable'})."


def resolve_uncertain(state_path: Path, resolution: str) -> str:
    with state_lock(state_path):
        if not state_path.exists():
            raise ValueError("No LinkedIn state file exists yet.")
        state = json.loads(state_path.read_text(encoding="utf-8"))
        uncertain = state.get("in_flight")
        if not uncertain:
            raise ValueError("There is no uncertain LinkedIn send to resolve.")
        if resolution == "posted":
            state["published"][uncertain["post_id"]] = {
                "published_on": uncertain["attempted_on"],
                "linkedin_urn": "manually-confirmed",
                "http_status": None,
            }
        state["in_flight"] = None
        save_state(state_path, state)
    return f"Cleared uncertain send using resolution: {resolution}."


def preview(state_path: Path, today: dt.date) -> str:
    if state_path.exists():
        state = json.loads(state_path.read_text(encoding="utf-8"))
    else:
        year = int(os.environ.get("LINKEDIN_PLAN_YEAR", "2026"))
        posts = parse_plan(PLAN_PATH.read_text(encoding="utf-8"), year)
        state = {
            "queue": [
                post for post in posts if post["planned_on"] >= today.isoformat()
            ],
            "published": {},
        }
    pending = [
        post for post in state["queue"] if post["id"] not in state["published"]
    ]
    if not pending:
        return "No complete future-dated drafts remain in the plan."
    return "\n\n".join(
        f"Day {post['day']} | planned {post['planned_on']} | {post['title']}\n"
        f"{post['text']}"
        for post in pending
    )


def refresh_queue(state_path: Path, today: dt.date) -> str:
    with state_lock(state_path):
        state = load_or_create_state(state_path, today)
        known_ids = {
            post["id"] for post in state["queue"]
        } | set(state["published"])
        year = int(os.environ.get("LINKEDIN_PLAN_YEAR", "2026"))
        additions = [
            post
            for post in parse_plan(PLAN_PATH.read_text(encoding="utf-8"), year)
            if post["planned_on"] >= today.isoformat() and post["id"] not in known_ids
        ]
        state["queue"].extend(additions)
        save_state(state_path, state)
    return f"Added {len(additions)} new future-dated draft(s) to the queue."


def install_launchd() -> str:
    credentials()
    agents = Path.home() / "Library" / "LaunchAgents"
    agents.mkdir(parents=True, exist_ok=True)
    plist_path = agents / f"{LAUNCHD_LABEL}.plist"
    if plist_path.exists():
        raise FileExistsError(
            f"{plist_path} already exists; inspect or remove it before reinstalling."
        )
    logs = Path.home() / "Library" / "Logs"
    logs.mkdir(parents=True, exist_ok=True)
    config = {
        "Label": LAUNCHD_LABEL,
        "ProgramArguments": [sys.executable, str(Path(__file__).resolve()), "--publish-due"],
        "WorkingDirectory": str(ROOT),
        "StartCalendarInterval": [
            {"Weekday": weekday, "Hour": 8, "Minute": 30}
            for weekday in range(2, 7)
        ],
        "StandardOutPath": str(logs / "solar-storage-linkedin.log"),
        "StandardErrorPath": str(logs / "solar-storage-linkedin-error.log"),
    }
    with plist_path.open("wb") as file:
        plistlib.dump(config, file)
    plist_path.chmod(0o600)
    subprocess.run(
        ["launchctl", "bootstrap", f"gui/{os.getuid()}", str(plist_path)],
        check=True,
    )
    return f"Weekday 08:30 publisher installed: {plist_path}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group(required=True)
    actions.add_argument("--preview", action="store_true")
    actions.add_argument("--publish-due", action="store_true")
    actions.add_argument("--install-launchd", action="store_true")
    actions.add_argument("--refresh-queue", action="store_true")
    actions.add_argument(
        "--resolve-uncertain", choices=("posted", "retry"), metavar="posted|retry"
    )
    args = parser.parse_args(argv)
    load_dotenv()

    try:
        if args.preview:
            print(preview(default_state_path(), dt.datetime.now().astimezone().date()))
        elif args.install_launchd:
            print(install_launchd())
        elif args.refresh_queue:
            print(refresh_queue(default_state_path(), dt.datetime.now().astimezone().date()))
        elif args.resolve_uncertain:
            print(resolve_uncertain(default_state_path(), args.resolve_uncertain))
        else:
            token, author, version = credentials()
            print(publish_due(default_state_path(), token, author, version))
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error:
        print(f"LinkedIn autopost error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

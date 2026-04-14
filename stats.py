import argparse
import requests
from datetime import datetime, timezone
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box
from collections import Counter

console = Console()

BASE_URL = "https://api.github.com"

def get_headers(token=None):
    headers = {"Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers

def fetch_user(username, headers):
    res = requests.get(f"{BASE_URL}/users/{username}", headers=headers)
    if res.status_code == 404:
        console.print(f"[red]User '{username}' not found.[/red]")
        exit(1)
    res.raise_for_status()
    return res.json()

def fetch_repos(username, headers):
    repos = []
    page = 1
    while True:
        res = requests.get(
            f"{BASE_URL}/users/{username}/repos",
            headers=headers,
            params={"per_page": 100, "page": page, "type": "owner"}
        )
        res.raise_for_status()
        data = res.json()
        if not data:
            break
        repos.extend(data)
        page += 1
    return repos

def fetch_events(username, headers):
    res = requests.get(
        f"{BASE_URL}/users/{username}/events/public",
        headers=headers,
        params={"per_page": 100}
    )
    res.raise_for_status()
    return res.json()

def compute_streak(events):
    push_dates = set()
    for event in events:
        if event.get("type") == "PushEvent":
            date_str = event["created_at"][:10]
            push_dates.add(date_str)

    if not push_dates:
        return 0

    sorted_dates = sorted(push_dates, reverse=True)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    yesterday = datetime.now(timezone.utc)

    streak = 0
    prev = None
    for d in sorted_dates:
        if prev is None:
            if d == today or True:
                streak = 1
                prev = d
        else:
            from datetime import timedelta
            prev_dt = datetime.strptime(prev, "%Y-%m-%d")
            curr_dt = datetime.strptime(d, "%Y-%m-%d")
            if (prev_dt - curr_dt).days == 1:
                streak += 1
                prev = d
            else:
                break
    return streak

def top_languages(repos, top_n=5):
    lang_counter = Counter()
    for repo in repos:
        if repo.get("language"):
            lang_counter[repo["language"]] += 1
    return lang_counter.most_common(top_n)

def print_profile(user):
    joined = datetime.strptime(user["created_at"], "%Y-%m-%dT%H:%M:%SZ").strftime("%b %Y")
    lines = [
        f"[bold]{user['name'] or user['login']}[/bold]",
        f"[dim]{user.get('bio') or 'No bio'}[/dim]",
        f"",
        f"[cyan]Followers:[/cyan] {user['followers']}   [cyan]Following:[/cyan] {user['following']}",
        f"[cyan]Public repos:[/cyan] {user['public_repos']}   [cyan]Joined:[/cyan] {joined}",
    ]
    if user.get("location"):
        lines.append(f"[cyan]Location:[/cyan] {user['location']}")
    console.print(Panel("\n".join(lines), title=f"[bold blue]github/{user['login']}[/bold blue]", expand=False))

def print_repos(repos):
    sorted_repos = sorted(repos, key=lambda r: r["stargazers_count"], reverse=True)[:8]
    table = Table(title="Top Repositories", box=box.SIMPLE_HEAVY, show_lines=False)
    table.add_column("Repo", style="bold white", no_wrap=True)
    table.add_column("Stars", justify="right", style="yellow")
    table.add_column("Forks", justify="right", style="cyan")
    table.add_column("Language", style="magenta")
    table.add_column("Updated", style="dim")

    for repo in sorted_repos:
        updated = datetime.strptime(repo["updated_at"], "%Y-%m-%dT%H:%M:%SZ").strftime("%d %b %Y")
        table.add_row(
            repo["name"],
            str(repo["stargazers_count"]),
            str(repo["forks_count"]),
            repo.get("language") or "-",
            updated
        )
    console.print(table)

def print_languages(langs):
    table = Table(title="Top Languages", box=box.SIMPLE_HEAVY)
    table.add_column("Language", style="magenta bold")
    table.add_column("Repos", justify="right", style="cyan")
    for lang, count in langs:
        table.add_row(lang, str(count))
    console.print(table)

def print_streak(streak, events):
    push_count = sum(1 for e in events if e.get("type") == "PushEvent")
    color = "green" if streak >= 3 else "yellow" if streak >= 1 else "red"
    console.print(Panel(
        f"[{color}]Current push streak: {streak} day(s)[/{color}]\n"
        f"[dim]Push events in last 100 public events: {push_count}[/dim]",
        title="Activity",
        expand=False
    ))

def main():
    parser = argparse.ArgumentParser(
        description="GitHub Stats CLI — view your GitHub profile stats in the terminal."
    )
    parser.add_argument("username", help="GitHub username")
    parser.add_argument("--token", "-t", help="GitHub personal access token (for higher rate limits)", default=None)
    parser.add_argument("--repos", "-r", action="store_true", help="Show top repositories")
    parser.add_argument("--langs", "-l", action="store_true", help="Show top languages")
    parser.add_argument("--streak", "-s", action="store_true", help="Show activity streak")
    parser.add_argument("--all", "-a", action="store_true", help="Show everything")
    args = parser.parse_args()

    show_all = args.all or not any([args.repos, args.langs, args.streak])
    headers = get_headers(args.token)

    with console.status("[bold blue]Fetching GitHub data...[/bold blue]"):
        user = fetch_user(args.username, headers)
        repos = fetch_repos(args.username, headers) if (show_all or args.repos or args.langs) else []
        events = fetch_events(args.username, headers) if (show_all or args.streak) else []

    console.print()
    print_profile(user)

    if show_all or args.repos:
        print_repos(repos)

    if show_all or args.langs:
        langs = top_languages(repos)
        if langs:
            print_languages(langs)

    if show_all or args.streak:
        streak = compute_streak(events)
        print_streak(streak, events)

    console.print()

if __name__ == "__main__":
    main()
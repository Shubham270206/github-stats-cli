# GitHub Stats CLI

A terminal tool to view any GitHub user's profile stats, top repositories, language breakdown, and push streak — all in a clean, colorful CLI output powered by [`rich`](https://github.com/Textualize/rich).

## Demo

```
$ python stats.py Shubham270206 --all
```

```
╭─ github/Shubham270206 ──────────────────╮
│ Shubham Sinha                           │
│ B.Tech CSE (AI/ML) @ VIT Bhopal        │
│                                         │
│ Followers: 12   Following: 8            │
│ Public repos: 14   Joined: Aug 2023     │
│ Location: Bhopal, India                 │
╰─────────────────────────────────────────╯

 Top Repositories
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
 Repo                  Stars  Forks  Language   Updated
 aml-monitoring           12      3  Python     10 Apr 2025
 binance-futures-bot        5      1  Python     02 Apr 2025
 ...

 Top Languages
━━━━━━━━━━━━━━
 Language   Repos
 Python        9
 JavaScript    3
 C++           2

╭─ Activity ──────────────────────────────╮
│ Current push streak: 4 day(s)           │
│ Push events in last 100 events: 23      │
╰─────────────────────────────────────────╯
```

## Setup

```bash
git clone https://github.com/<your-username>/github-stats-cli
cd github-stats-cli
pip install -r requirements.txt
```

## Usage

```bash
# Show everything
python stats.py <username> --all

# Show only repos
python stats.py <username> --repos

# Show only languages
python stats.py <username> --langs

# Show only streak
python stats.py <username> --streak

# Use a personal access token (avoids rate limiting)
python stats.py <username> --all --token <your_token>
```

## Flags

| Flag | Short | Description |
|------|-------|-------------|
| `--all` | `-a` | Show profile + repos + languages + streak |
| `--repos` | `-r` | Show top 8 repositories by stars |
| `--langs` | `-l` | Show top 5 languages by repo count |
| `--streak` | `-s` | Show recent push activity streak |
| `--token` | `-t` | GitHub personal access token |

> No token = 60 requests/hour limit. With a token = 5000/hour.
> Generate one at: https://github.com/settings/tokens (no scopes needed for public data)

## Tech

- **[GitHub REST API](https://docs.github.com/en/rest)** — public data, no auth required
- **[rich](https://github.com/Textualize/rich)** — terminal tables and panels
- **[requests](https://requests.readthedocs.io/)** — HTTP calls
- **argparse** — CLI flag parsing (stdlib)

## Author

[Shubham Sinha](https://github.com/Shubham270206)
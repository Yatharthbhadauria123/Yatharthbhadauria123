
import json
import os
import urllib.request
from datetime import datetime, timezone
from urllib.parse import quote

USERNAME = os.environ.get(
    "GITHUB_REPOSITORY_OWNER",
    "Yatharthbhadauria123"
)

TOKEN = os.environ["GITHUB_TOKEN"]


def github_api(path):
    request = urllib.request.Request(
        "https://api.github.com" + path,
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "profile-readme-updater"
        }
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode())


def clean(value):
    return str(value or "").replace("|", "\\|").replace("\n", " ").strip()


def main():
    profile = github_api(f"/users/{quote(USERNAME)}")

    repos = github_api(
        f"/users/{quote(USERNAME)}/repos?per_page=100&sort=updated&type=owner"
    )

    repos = [
        repo for repo in repos
        if not repo.get("fork")
        and not repo.get("archived")
        and repo["name"].lower() != USERNAME.lower()
    ]

    repos.sort(
        key=lambda repo: (
            repo.get("stargazers_count", 0),
            repo.get("updated_at", "")
        ),
        reverse=True
    )

    # Detect programming languages
    languages = {}

    for repo in repos[:30]:
        try:
            data = github_api(
                f"/repos/{USERNAME}/{repo['name']}/languages"
            )

            for language, amount in data.items():
                languages[language] = (
                    languages.get(language, 0) + amount
                )

        except Exception as error:
            print(f"Skipping {repo['name']}: {error}")

    top_languages = sorted(
        languages,
        key=languages.get,
        reverse=True
    )[:8]

    # Automatically discover projects
    project_rows = []

    for repo in repos[:8]:
        description = clean(
            repo.get("description")
        ) or "No description added yet."

        project_rows.append(
            f"| [{clean(repo['name'])}]({repo['html_url']}) "
            f"| {description} "
            f"| ⭐ {repo.get('stargazers_count', 0)} |"
        )

    if not project_rows:
        project_rows = [
            "| No public projects yet | Publish a repository to show it here. | — |"
        ]

    name = clean(profile.get("name") or profile["login"])
    bio = clean(profile.get("bio")) or "Developer building useful things for the web."
    location = clean(profile.get("location")) or "Not specified"

    website = clean(profile.get("blog"))

    if website and not website.startswith(("https://", "http://")):
        website = "https://" + website

    website_md = (
        f"[{website}]({website})"
        if website else "Not set on GitHub"
    )

    avatar = profile.get("avatar_url")
    updated = datetime.now(timezone.utc).strftime(
        "%Y-%m-%d %H:%M UTC"
    )

    readme = f"""<div align="center">

<img width="100%" src="https://capsule-render.vercel.app/api?type=waving&height=220&color=0:020617,50:082f49,100:06b6d4&text={quote(name.upper())}&fontSize=42&fontColor=ffffff&fontAlignY=40&desc=FULL%20STACK%20WEB%20DEVELOPER&descAlignY=60&descSize=17&animation=fadeIn" />

<br/><br/>

<a href="https://github.com/{USERNAME}">
<img src="{avatar}" width="170" alt="{name} profile picture"/>
</a>

<br/><br/>

<img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=600&size=19&duration=2500&pause=700&color=22D3EE&center=true&vCenter=true&width=600&lines=Hey%2C+I'm+{quote(name)};Full+Stack+Web+Developer;Building+Ideas+Into+Reality"/>

<br/><br/>

<a href="https://github.com/{USERNAME}?tab=repositories">
<img src="https://img.shields.io/badge/EXPLORE-PROJECTS-082f49?style=for-the-badge&logo=github&logoColor=22d3ee"/>
</a>

<a href="https://github.com/{USERNAME}">
<img src="https://img.shields.io/badge/GITHUB-PROFILE-0e7490?style=for-the-badge&logo=github&logoColor=white"/>
</a>

</div>

---

<h2 align="center">⚡ ABOUT ME</h2>

<div align="center">

**{name}** · `{USERNAME}`

{bio}

📍 **Location:** {location}

🌐 **Website:** {website_md}

</div>

---

<h2 align="center">📡 LIVE GITHUB PROFILE</h2>

<div align="center">

| PUBLIC REPOSITORIES | FOLLOWERS | FOLLOWING |
|:---:|:---:|:---:|
| **{profile.get('public_repos', 0)}** | **{profile.get('followers', 0)}** | **{profile.get('following', 0)}** |

</div>

---

<h2 align="center">🛠️ LANGUAGES DETECTED</h2>

<div align="center">

{" · ".join(top_languages) if top_languages else "No public language data found yet."}

</div>

---

<h2 align="center">🚀 AUTO-DISCOVERED PROJECTS</h2>

| Repository | Description | Stars |
|:--|:--|:--:|
{chr(10).join(project_rows)}

---

<h2 align="center">📊 GITHUB ANALYTICS</h2>

<div align="center">

<img width="49%" src="https://github-readme-stats.vercel.app/api?username={USERNAME}&show_icons=true&hide_border=true&bg_color=020617&title_color=22d3ee&icon_color=22d3ee&text_color=e2e8f0"/>

<img width="49%" src="https://github-readme-stats.vercel.app/api/top-langs/?username={USERNAME}&layout=compact&hide_border=true&bg_color=020617&title_color=22d3ee&text_color=e2e8f0"/>

<br/><br/>

<img width="85%" src="https://streak-stats.demolab.com?user={USERNAME}&theme=transparent&hide_border=true&ring=22d3ee&fire=06b6d4&currStreakLabel=22d3ee&sideLabels=e2e8f0&dates=94a3b8"/>

</div>

---

<div align="center">

**"Build. Learn. Improve. Repeat."**

<sub>Automatically refreshed by GitHub Actions · Last update: {updated}</sub>

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:06b6d4,100:020617&height=110&section=footer"/>

</div>
"""

    with open("README.md", "w", encoding="utf-8") as file:
        file.write(readme)

    print("Profile README successfully generated!")


if __name__ == "__main__":
    main()

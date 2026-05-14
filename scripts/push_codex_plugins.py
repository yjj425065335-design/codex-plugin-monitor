import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone


GITHUB_SEARCH_URL = "https://api.github.com/search/repositories"
TOPIC_QUERY = "topic:codex-plugin"


def request_json(url, *, method="GET", payload=None, headers=None):
    body = None
    merged_headers = {"User-Agent": "codex-plugin-top10-monitor"}
    if headers:
        merged_headers.update(headers)

    if payload is not None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        merged_headers["Content-Type"] = "application/json"

    request = urllib.request.Request(url, data=body, headers=merged_headers, method=method)
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def fetch_top_repositories(limit=10):
    params = urllib.parse.urlencode(
        {
            "q": TOPIC_QUERY,
            "sort": "stars",
            "order": "desc",
            "per_page": limit,
        }
    )
    data = request_json(f"{GITHUB_SEARCH_URL}?{params}")
    return data.get("items", [])[:limit]


def describe(repo):
    description = repo.get("description") or "暂无项目描述。"
    return description.strip().replace("\n", " ")


def build_markdown(repos):
    checked_at = datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M:%S %Z")
    lines = [
        "# Codex 插件 Top 10",
        f"> 更新时间：{checked_at}",
        "> 数据源：GitHub topic:codex-plugin，按 stars 排序",
        "",
    ]

    for index, repo in enumerate(repos, start=1):
        name = repo["full_name"]
        url = repo["html_url"]
        stars = repo["stargazers_count"]
        updated_at = repo["updated_at"][:10]
        lines.extend(
            [
                f"{index}. [{name}]({url})",
                f"   stars: {stars} / 更新: {updated_at}",
                f"   {describe(repo)}",
            ]
        )

    return "\n".join(lines)


def push_to_wecom(webhook_url, content):
    payload = {
        "msgtype": "markdown",
        "markdown": {
            "content": content,
        },
    }
    return request_json(webhook_url, method="POST", payload=payload)


def main():
    webhook_url = os.environ.get("WECHAT_WEBHOOK_URL")
    if not webhook_url:
        print("Missing WECHAT_WEBHOOK_URL environment variable.", file=sys.stderr)
        return 1

    try:
        repos = fetch_top_repositories()
        if not repos:
            print("No repositories found.", file=sys.stderr)
            return 1

        content = build_markdown(repos)
        result = push_to_wecom(webhook_url, content)
        print(json.dumps(result, ensure_ascii=False))

        if result.get("errcode") != 0:
            return 1
        return 0
    except urllib.error.HTTPError as exc:
        print(exc.read().decode("utf-8", errors="replace"), file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"Failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

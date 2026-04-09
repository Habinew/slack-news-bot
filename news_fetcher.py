"""Google News RSS와 한국 뉴스를 수집하는 모듈"""

import feedparser
import re
import html
import requests
from datetime import datetime, timedelta, timezone
from urllib.parse import quote
from config import (
    GLOBAL_KEYWORDS,
    KOREAN_KEYWORDS,
    MAX_GLOBAL_ARTICLES,
    MAX_KOREAN_ARTICLES,
)


KST = timezone(timedelta(hours=9))


def _clean_html(raw_html: str) -> str:
    """HTML 태그 제거 및 엔티티 디코딩"""
    text = re.sub(r"<[^>]+>", "", raw_html)
    return html.unescape(text).strip()


def _parse_date(entry) -> datetime:
    """RSS 엔트리의 날짜를 파싱"""
    if hasattr(entry, "published_parsed") and entry.published_parsed:
        return datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)
    if hasattr(entry, "updated_parsed") and entry.updated_parsed:
        return datetime(*entry.updated_parsed[:6], tzinfo=timezone.utc)
    return datetime.now(timezone.utc)


def _is_recent(entry, hours: int = 48) -> bool:
    """최근 N시간 이내의 기사인지 확인"""
    pub_date = _parse_date(entry)
    cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)
    return pub_date > cutoff


def _fetch_article_snippet(url: str, max_len: int = 200) -> str:
    """기사 URL에서 본문 일부를 추출"""
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        resp = requests.get(url, headers=headers, timeout=8, allow_redirects=True)
        resp.raise_for_status()
        text = resp.text

        # meta description 추출 시도
        meta_match = re.search(
            r'<meta\s+(?:[^>]*?\s+)?(?:name|property)\s*=\s*["\'](?:description|og:description)["\'][^>]*?\s+content\s*=\s*["\']([^"\']+)["\']',
            text, re.IGNORECASE
        )
        if not meta_match:
            meta_match = re.search(
                r'<meta\s+content\s*=\s*["\']([^"\']+)["\'][^>]*?\s+(?:name|property)\s*=\s*["\'](?:description|og:description)["\']',
                text, re.IGNORECASE
            )

        if meta_match:
            desc = html.unescape(meta_match.group(1)).strip()
            if len(desc) > 20:  # 너무 짧은 description 무시
                return desc[:max_len]

        # meta description이 없으면 <p> 태그에서 추출
        paragraphs = re.findall(r"<p[^>]*>(.+?)</p>", text, re.DOTALL)
        for p in paragraphs:
            clean = _clean_html(p)
            if len(clean) > 40:  # 의미 있는 길이의 문단만
                return clean[:max_len]

    except Exception:
        pass

    return ""


def fetch_google_news(keywords: list[str], max_articles: int, lang: str = "en") -> list[dict]:
    """Google News RSS에서 키워드 기반 기사 수집"""
    articles = []
    seen_titles = set()

    for keyword in keywords:
        encoded = quote(keyword)
        if lang == "ko":
            url = f"https://news.google.com/rss/search?q={encoded}&hl=ko&gl=KR&ceid=KR:ko"
        else:
            url = f"https://news.google.com/rss/search?q={encoded}&hl=en&gl=US&ceid=US:en"

        feed = feedparser.parse(url)

        for entry in feed.entries:
            if not _is_recent(entry):
                continue

            title = _clean_html(entry.get("title", ""))
            if title in seen_titles:
                continue
            seen_titles.add(title)

            # Google News는 source를 title에 포함 (e.g., "Title - Source")
            source = ""
            if " - " in title:
                parts = title.rsplit(" - ", 1)
                title = parts[0]
                source = parts[1]

            articles.append({
                "title": title,
                "link": entry.get("link", ""),
                "source": source,
                "published": _parse_date(entry),
                "summary": "",  # 나중에 본문에서 추출
                "keyword": keyword,
                "lang": lang,
            })

    # 최신순 정렬 후 상위 N개
    articles.sort(key=lambda x: x["published"], reverse=True)
    articles = articles[:max_articles]

    # 선정된 기사들의 본문 snippet 추출
    for a in articles:
        print(f"  📄 본문 추출 중: {a['title'][:40]}...")
        a["summary"] = _fetch_article_snippet(a["link"])

    return articles


def fetch_global_news() -> list[dict]:
    """해외 뉴스 수집"""
    return fetch_google_news(GLOBAL_KEYWORDS, MAX_GLOBAL_ARTICLES, lang="en")


def fetch_korean_news() -> list[dict]:
    """한국 뉴스 수집"""
    return fetch_google_news(KOREAN_KEYWORDS, MAX_KOREAN_ARTICLES, lang="ko")


def fetch_all_news() -> dict:
    """전체 뉴스 수집"""
    return {
        "global": fetch_global_news(),
        "korean": fetch_korean_news(),
        "fetched_at": datetime.now(KST).strftime("%Y-%m-%d %H:%M KST"),
    }


if __name__ == "__main__":
    result = fetch_all_news()
    print(f"\n=== 해외 뉴스 ({len(result['global'])}건) ===")
    for a in result["global"]:
        print(f"  [{a['source']}] {a['title']}")
        if a["summary"]:
            print(f"    → {a['summary'][:80]}")
    print(f"\n=== 국내 뉴스 ({len(result['korean'])}건) ===")
    for a in result["korean"]:
        print(f"  [{a['source']}] {a['title']}")
        if a["summary"]:
            print(f"    → {a['summary'][:80]}")

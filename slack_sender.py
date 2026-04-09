"""Slack으로 뉴스 브리핑을 전송하는 모듈"""

import os
import json
import requests
from datetime import datetime, timedelta, timezone


KST = timezone(timedelta(hours=9))


def _build_blocks(global_briefing: str, korean_articles: list[dict], fetched_at: str) -> list[dict]:
    """Slack Block Kit 형식의 메시지 블록 생성"""
    today = datetime.now(KST).strftime("%Y년 %m월 %d일 (%a)")

    blocks = [
        {
            "type": "header",
            "text": {
                "type": "plain_text",
                "text": f"📰 Daily News Briefing — {today}",
            },
        },
        {"type": "divider"},
        # ── 해외 뉴스 섹션 ──
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": "*🌍 해외 뉴스 브리핑*",
            },
        },
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": global_briefing[:3000],  # Slack 블록 텍스트 제한
            },
        },
        {"type": "divider"},
        # ── 국내 뉴스 섹션 ──
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": "*🇰🇷 국내 뉴스*",
            },
        },
    ]

    # 국내 기사 추가
    for a in korean_articles:
        source = f"[{a['source']}] " if a.get("source") else ""
        summary_line = ""
        if a.get("summary"):
            snippet = a["summary"][:120].strip()
            # 제목과 같거나, Google 기본 문구면 스킵
            if (snippet
                and snippet != a["title"]
                and len(snippet) > 20
                and "comprehensive up-to-date" not in snippet.lower()
                and "google news" not in snippet.lower()):
                summary_line = f"\n  _{snippet}_"
        blocks.append({
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"• {source}*{a['title']}*{summary_line}\n  <{a['link']}|기사 보기>",
            },
        })

    # 푸터
    blocks.append({"type": "divider"})
    blocks.append({
        "type": "context",
        "elements": [
            {
                "type": "mrkdwn",
                "text": f"⏰ {fetched_at} | 🤖 Daily News Bot",
            }
        ],
    })

    return blocks


def send_to_slack(global_briefing: str, korean_articles: list[dict], fetched_at: str):
    """Slack 채널로 메시지 전송"""
    token = os.environ.get("SLACK_BOT_TOKEN")
    channel = os.environ.get("SLACK_CHANNEL_ID")

    if not token or not channel:
        raise ValueError("SLACK_BOT_TOKEN and SLACK_CHANNEL_ID environment variables are required")

    blocks = _build_blocks(global_briefing, korean_articles, fetched_at)

    response = requests.post(
        "https://slack.com/api/chat.postMessage",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json; charset=utf-8",
        },
        json={
            "channel": channel,
            "text": f"📰 Daily News Briefing — {fetched_at}",
            "blocks": blocks,
        },
    )

    data = response.json()
    if not data.get("ok"):
        raise RuntimeError(f"Slack API error: {data.get('error', 'unknown')}")

    print(f"✅ Slack 전송 성공: {channel}")
    return data

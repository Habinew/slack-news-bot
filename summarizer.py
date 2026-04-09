"""해외 기사를 한국어로 브리핑하는 모듈 — OpenAI 또는 무료 번역 사용"""

import os
from translator import translate_to_korean


def summarize_global_articles(articles: list[dict]) -> str:
    """해외 기사들을 한국어로 요약 브리핑"""
    if not articles:
        return "해외 관련 기사가 없습니다."

    api_key = os.environ.get("OPENAI_API_KEY")
    if api_key:
        try:
            return _openai_summary(articles, api_key)
        except Exception as e:
            print(f"⚠️ OpenAI API 실패 ({e}), 자동 번역으로 대체합니다.")

    return _translated_summary(articles)


def _openai_summary(articles: list[dict], api_key: str) -> str:
    """OpenAI API로 고급 브리핑 생성"""
    from openai import OpenAI
    client = OpenAI(api_key=api_key)

    articles_text = ""
    for i, a in enumerate(articles, 1):
        articles_text += f"\n{i}. [{a['source']}] {a['title']}\n"
        if a.get("summary"):
            articles_text += f"   {a['summary'][:300]}\n"
        articles_text += f"   URL: {a['link']}\n"

    prompt = f"""다음은 오늘의 해외 패션/유통/소비 관련 뉴스 기사들입니다.
각 기사를 한국어로 간결하게 브리핑해주세요.

규칙:
1. 각 기사당 2-3줄로 핵심만 요약
2. 한국 독자(패션마케팅 연구자)가 왜 관심을 가져야 하는지 한 줄 코멘트 추가
3. 전문 용어는 영문 병기 (예: 지속가능 패션(sustainable fashion))
4. 출처와 원문 링크 유지

기사 목록:
{articles_text}
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "당신은 패션마케팅 연구자를 위한 해외 뉴스 브리핑 전문가입니다. 간결하고 핵심적으로 요약합니다."},
            {"role": "user", "content": prompt},
        ],
        max_tokens=2000,
        temperature=0.3,
    )

    return response.choices[0].message.content


def _translated_summary(articles: list[dict]) -> str:
    """무료 Google Translate로 번역 브리핑"""
    lines = []
    for i, a in enumerate(articles, 1):
        # 제목 번역
        kr_title = translate_to_korean(a["title"])

        # 본문 요약 번역 (제목과 다른 내용일 때만)
        snippet = ""
        if a.get("summary"):
            raw = a["summary"][:200].strip()
            # summary가 제목과 거의 같으면 스킵
            if raw.lower() != a["title"].lower() and len(raw) > 20:
                snippet = translate_to_korean(raw)

        lines.append(f"*{i}. [{a['source']}]*")
        lines.append(f"   🇰🇷 {kr_title}")
        if snippet:
            lines.append(f"   📋 _{snippet}_")
        lines.append(f"   <{a['link']}|원문 보기>")
        lines.append("")

    return "\n".join(lines)

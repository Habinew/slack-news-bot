"""Daily News Bot — 메인 실행 스크립트"""

from news_fetcher import fetch_all_news
from summarizer import summarize_global_articles
from slack_sender import send_to_slack


def run():
    print("🔄 뉴스 수집 중...")
    news = fetch_all_news()

    print(f"  해외: {len(news['global'])}건, 국내: {len(news['korean'])}건")

    print("🔄 해외 뉴스 한국어 브리핑 생성 중...")
    global_briefing = summarize_global_articles(news["global"])

    print("🔄 Slack 전송 중...")
    send_to_slack(global_briefing, news["korean"], news["fetched_at"])

    print("✅ 완료!")


if __name__ == "__main__":
    run()

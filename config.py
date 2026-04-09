"""뉴스봇 설정"""

# ── Google News RSS 검색 키워드 (영문) ──
GLOBAL_KEYWORDS = [
    "fashion marketing",
    "fashion brand strategy",
    "retail trends 2026",
    "consumer behavior fashion",
    "luxury brand",
    "fashion sustainability",
    "e-commerce fashion",
    "Gen Z fashion",
    "fashion technology AI",
]

# ── 연합뉴스 RSS 카테고리 ──
YONHAP_FEEDS = [
    "https://www.yonhapnewstv.co.kr/category/news/economy/feed",  # 경제
]

# ── 한국 뉴스 RSS (네이버 뉴스 검색) ──
KOREAN_KEYWORDS = [
    "패션 마케팅",
    "유통 트렌드",
    "소비 트렌드",
    "브랜드 전략",
    "MZ세대 소비",
    "이커머스",
    "럭셔리 브랜드",
    "지속가능 패션",
]

# ── 기사 수 설정 ──
MAX_GLOBAL_ARTICLES = 5    # 해외 기사 최대 수
MAX_KOREAN_ARTICLES = 5    # 국내 기사 최대 수

# ── Slack 메시지 설정 ──
SLACK_MESSAGE_HEADER = "📰 오늘의 뉴스 브리핑"

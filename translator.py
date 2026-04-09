"""무료 Google Translate API를 사용한 번역 모듈"""

import requests
import re


def translate_to_korean(text: str) -> str:
    """영문 텍스트를 한국어로 번역 (무료 Google Translate API)"""
    if not text:
        return ""

    # 너무 긴 텍스트는 잘라냄
    text = text[:500]

    try:
        url = "https://translate.googleapis.com/translate_a/single"
        params = {
            "client": "gtx",
            "sl": "en",
            "tl": "ko",
            "dt": "t",
            "q": text,
        }
        response = requests.get(url, params=params, timeout=10)
        result = response.json()

        translated = ""
        for sentence in result[0]:
            if sentence[0]:
                translated += sentence[0]
        return translated.strip()

    except Exception:
        return text  # 번역 실패 시 원문 반환

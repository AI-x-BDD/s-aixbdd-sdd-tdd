"""1A2B 的輸入規則與計分，不碰資料庫。"""

import re

from .domain.errors import InvalidInput

NICKNAME_HINT = "請輸入 1 到 12 個字的暱稱"


def validate_nickname(nickname: str) -> str:
    if not 1 <= len(nickname) <= 12:
        raise InvalidInput(NICKNAME_HINT)
    return nickname


CODE_HINT = "請輸入 4 位數字的配對碼"


def validate_code(code: str) -> str:
    if not re.fullmatch(r"[0-9]{4}", code):
        raise InvalidInput(CODE_HINT)
    return code


SECRET_HINT = "請輸入 4 個不重複的數字"


def is_four_distinct_digits(value: str) -> bool:
    return bool(re.fullmatch(r"[0-9]{4}", value)) and len(set(value)) == 4


def validate_secret(secret: str) -> str:
    if not is_four_distinct_digits(secret):
        raise InvalidInput(SECRET_HINT)
    return secret


def validate_guess(guess: str) -> str:
    if not is_four_distinct_digits(guess):
        raise InvalidInput(SECRET_HINT)
    return guess


def score(secret: str, guess: str) -> tuple[int, int]:
    """回傳 (A, B)：A 是數字和位置都對，B 是數字對但位置不對。"""
    a = sum(s == g for s, g in zip(secret, guess))
    b = len(set(secret) & set(guess)) - a
    return a, b

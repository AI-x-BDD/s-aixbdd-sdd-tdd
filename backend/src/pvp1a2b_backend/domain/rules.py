"""1A2B 的輸入規則與計分。"""

import re
from typing import NamedTuple

from .errors import InvalidInput

NICKNAME_MAX_LENGTH = 12


def parse_nickname(text: str) -> str:
    """暱稱 1 到 12 個字（FR-014）。"""
    if not 1 <= len(text) <= NICKNAME_MAX_LENGTH:
        raise InvalidInput("請輸入 1 到 12 個字的暱稱")
    return text


def parse_match_code(text: str) -> str:
    """配對碼是 4 位數字，可以重複、可以 0 開頭（FR-007）。"""
    if not _is_four_digits(text):
        raise InvalidInput("請輸入 4 位數字的配對碼")
    return text


def parse_number(text: str) -> str:
    """秘密答案和猜測都是 4 個不重複的數字，可以 0 開頭（FR-003、FR-011）。"""
    if not (_is_four_digits(text) and len(set(text)) == 4):
        raise InvalidInput("請輸入 4 個不重複的數字")
    return text


class Score(NamedTuple):
    """幾 A 幾 B：A 是數字和位置都對，B 是數字對但位置不對。"""

    a: int
    b: int

    @property
    def is_all_correct(self) -> bool:
        return self.a == 4


def score(secret: str, guess: str) -> Score:
    a = sum(s == g for s, g in zip(secret, guess))
    b = len(set(secret) & set(guess)) - a
    return Score(a, b)


def _is_four_digits(text: str) -> bool:
    return re.fullmatch(r"[0-9]{4}", text) is not None

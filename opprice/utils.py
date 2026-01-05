 from __future__ import annotations
 
 import re
 from dataclasses import dataclass
 from datetime import datetime, timezone
 from typing import Iterable, Optional
 
 
 def utc_now_iso() -> str:
     return datetime.now(timezone.utc).replace(microsecond=0).isoformat()
 
 
 _JPY_PATTERNS: list[re.Pattern[str]] = [
     re.compile(r"¥\s*([0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)"),
     re.compile(r"([0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)\s*円"),
 ]
 
 
 def parse_jpy_amount(text: str) -> Optional[int]:
     """
     Parse an integer JPY amount from common Japanese ecommerce strings.
 
     Examples:
       - "¥12,800" -> 12800
       - "12,800円" -> 12800
       - "税込 ¥12,800" -> 12800
     """
     if not text:
         return None
 
     s = text.strip()
     for pat in _JPY_PATTERNS:
         m = pat.search(s)
         if not m:
             continue
         raw = m.group(1).replace(",", "")
         try:
             return int(raw)
         except ValueError:
             return None
 
     # Fallback: allow pure digits/commas
     digits = re.sub(r"[^0-9,]", "", s)
     if digits and re.fullmatch(r"[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+", digits):
         try:
             return int(digits.replace(",", ""))
         except ValueError:
             return None
 
     return None
 
 
 def looks_sold_out(texts: Iterable[str]) -> bool:
     joined = " ".join(t for t in texts if t).lower()
     markers = [
         "sold out",
         "out of stock",
         "在庫切れ",
         "売り切れ",
         "品切れ",
         "在庫なし",
         "予約終了",
     ]
     return any(m.lower() in joined for m in markers)
 
 
 @dataclass(frozen=True)
 class PriceResult:
     price_jpy: Optional[int]
     available: Optional[bool]
     raw: str
     method: str

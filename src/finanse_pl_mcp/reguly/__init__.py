"""Polskie reguły finansowe 2020-2027: podatki, ZUS, konta emerytalne, OKI, obligacje, kredyt i giełda.

Kwoty w złotych, stopy w procentach (4.4 to 4,4%). Każda funkcja zwraca słownik, a kwoty są zaokrąglone do grosza na samym końcu.
Ten sam kod istnieje w TypeScript (packages/ts). Zgodność obu wersji sprawdza vectors/golden_2027.json.
To obliczenia edukacyjne, bez porady podatkowej i inwestycyjnej.
"""
from .funkcje import FUNKCJE, REGULY, BladDanych, policz, stale_roku
from .funkcje import *  # noqa: F401,F403

__version__ = "2027.1.1"
__all__ = ["FUNKCJE", "REGULY", "BladDanych", "policz", "stale_roku", *FUNKCJE]

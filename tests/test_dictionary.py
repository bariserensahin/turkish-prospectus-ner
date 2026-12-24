"""Sözlük taban çizgisi: marka adı doz ve formdan ayrılır, metindeki kısa ad yakalanır."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src" / "models"), str(ROOT / "src" / "data")]
from common import tokenize  # noqa: E402
from run_dictionary import brand, key, predict  # noqa: E402


def test_brand_stops_at_dose_or_form():
    def b(s):
        return " ".join(brand(tokenize(s)))
    assert b("GLUCOTROL XL 5 MG TABLET") == "GLUCOTROL XL"
    assert b("BETADROPT % 0.5 GÖZ DAMLASI, ÇÖZELTİ") == "BETADROPT"
    assert b("NOLERJİ JEL") == "NOLERJİ"
    assert b("KREMAX KAPLı TABLET") == "KREMAX"


def test_predict_folds_i_and_needs_capital_for_brand():
    lex = {key(["FİNTEPLA"]): "ILAC", key(["GLUCOTROL", "XL"]): "ILAC", key(["glipizid"]): "ETKIN_MADDE"}
    assert predict(["FINTEPLA", "’yı", "alın"], lex, 2) == ["B-ILAC", "O", "O"]
    assert predict(["GLUCOTROL", "XL", "Glipizid"], lex, 2) == ["B-ILAC", "I-ILAC", "B-ETKIN_MADDE"]
    assert predict(["fintepla"], lex, 2) == ["O"]

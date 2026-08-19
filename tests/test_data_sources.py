import pytest
from data_sources import _normalizar_nome, _valor_brl


def test_valor_brl_exportado():
    assert _valor_brl("R$ 106.655,63  ( -57,16 %)") == pytest.approx(106655.63)
    assert _valor_brl("-") == 0.0


def test_normalizacao_de_vendedor():
    assert _normalizar_nome("009 - JULLY COELHO GOMES") == "jully coelho gomes"
    assert _normalizar_nome("MARIA ELOÍZA") == "maria eloiza"

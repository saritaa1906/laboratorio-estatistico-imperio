import pytest
import pandas as pd
from data_sources import _converter_data_argus, _normalizar_nome, _valor_brl


def test_valor_brl_exportado():
    assert _valor_brl("R$ 106.655,63  ( -57,16 %)") == pytest.approx(106655.63)
    assert _valor_brl("-") == 0.0


def test_normalizacao_de_vendedor():
    assert _normalizar_nome("009 - JULLY COELHO GOMES") == "jully coelho gomes"
    assert _normalizar_nome("MARIA ELOÍZA") == "maria eloiza"


def test_datas_iso_e_serial_excel():
    datas = _converter_data_argus(pd.Series([46218.5, "2026-08-03T09:56:37.000-03:00"]))
    assert datas.iloc[0] == pd.Timestamp("2026-07-15 12:00:00")
    assert datas.iloc[1] == pd.Timestamp("2026-08-03 09:56:37")

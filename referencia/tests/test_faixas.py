from pathlib import Path

from mp_agent.faixas import Limiares, carregar_faixas, decidir_campo

FAIXAS = Path(__file__).resolve().parents[1] / "config" / "faixas.yaml"


def test_faixas_vem_do_arquivo_e_sao_puras():
    f = carregar_faixas(FAIXAS)
    assert "resposta_da_base" in f and f["resposta_da_base"].ambigua == "nao_sei_e_transferir"
    lim = f["resposta_da_base"]
    assert lim.classificar(0.9) == "a_favor"
    assert lim.classificar(0.2) == "contra"
    assert lim.classificar(0.5) == "ambigua"


def test_tur_009_campo_ambiguo_executa_caminho_seguro():
    lim = Limiares("assunto", "nota", a_favor=0.75, contra=0.30, ambigua="perguntar_assunto")
    d = decidir_campo(lim, nota=0.5, valor_lido="troca")
    assert d.faixa == "ambigua" and d.valor is None and d.caminho_seguro == "perguntar_assunto"


def test_tur_010_mesma_leitura_e_mesmos_sinais_mesma_decisao():
    lim = Limiares("assunto", "nota", a_favor=0.75, contra=0.30, ambigua="perguntar_assunto")
    a = [decidir_campo(lim, 0.81, "troca") for _ in range(5)]
    assert len({(d.faixa, d.valor, d.caminho_seguro) for d in a}) == 1
    assert a[0].faixa == "a_favor" and a[0].valor == "troca"


def test_contra_descarta_a_leitura_do_modelo():
    lim = Limiares("classificacao", "nota", a_favor=0.70, contra=0.30, ambigua="campo_vazio")
    d = decidir_campo(lim, 0.1, "opcao_2")
    assert d.faixa == "contra" and d.valor is None


def test_sinal_invertido_fora_do_negocio():
    lim = Limiares("fora_do_negocio", "nota_max", a_favor=0.30, contra=0.60, ambigua="sem_resposta")
    assert lim.classificar(0.1) == "a_favor"   # nota baixa contra tudo: é fora do negócio
    assert lim.classificar(0.8) == "contra"
    assert lim.classificar(0.45) == "ambigua"

"""Testes do analisador de roteiro. Rodar: python3 -m unittest discover tests"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SCRIPT = RAIZ / "skills/viria/scripts/analisar_roteiro.py"
TEMPLATE = RAIZ / "skills/viria/templates/roteiro.md"


def rodar(caminho, *opcoes):
    return subprocess.run([sys.executable, str(SCRIPT), str(caminho), *opcoes],
                          capture_output=True, text=True, encoding="utf-8")


class Base(unittest.TestCase):
    def analisar(self, texto, *opcoes):
        with tempfile.TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / "roteiro.md"
            arquivo.write_text(texto, encoding="utf-8")
            return rodar(arquivo, *opcoes)

    def assertErroLimpo(self, r):
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertNotIn("Traceback", r.stderr)


class ExtracaoDaFala(Base):
    def test_exemplo_completo_conta_so_a_coluna_fala(self):
        exemplo, = (RAIZ / "examples").glob("roteiro-*-inversao-de-culpa.md")
        self.assertIn("Palavras faladas: 111\n", rodar(exemplo).stdout)

    def test_coluna_fala_e_achada_pelo_cabecalho(self):
        r = self.analisar("| Beat | Tempo | Fala (exata) |\n|:---|:---:|---|\n"
                          "| a | 0-3s | Você saiu pedindo desculpa. |\n")
        self.assertIn("Palavras faladas: 4\n", r.stdout)

    def test_tabela_sem_coluna_fala_e_ignorada(self):
        r = self.analisar("| Métrica | Valor |\n|---|---|\n| CTR | dois por cento |\n\n"
                          "Você saiu pedindo desculpa.\n")
        self.assertIn("Palavras faladas: 4\n", r.stdout)

    def test_texto_corrido_e_contado_inteiro_menos_titulos(self):
        r = self.analisar("# Título do roteiro\nUma frase.\nOutra frase aqui.\n")
        self.assertIn("Palavras faladas: 5\n", r.stdout)

    def test_mais_de_uma_tabela_de_fala_gera_aviso(self):
        tabela = "| Tempo | Fala |\n|---|---|\n| 0s | Uma frase. |\n"
        r = self.analisar(tabela + "\n" + tabela)
        self.assertIn("2 tabelas com coluna Fala", r.stdout)

    def test_template_vazio_nao_tem_fala(self):
        r = rodar(TEMPLATE)
        self.assertErroLimpo(r)
        self.assertIn("nenhuma fala", r.stderr)


class PedidosDeAcao(Base):
    def test_imperativos_em_portugues_sao_detectados(self):
        r = self.analisar("Manda pra quem precisa. Compartilhe agora. Siga o canal. "
                          "Salve este vídeo. Comente aqui. Clique no link. Se inscreva.")
        self.assertIn("7 pedidos de ação", r.stdout)

    def test_formas_do_mesmo_verbo_contam_uma_vez(self):
        r = self.analisar("Salva este vídeo. Salve mesmo. Compartilha com alguém.")
        self.assertNotIn("pedidos de ação", r.stdout)

    def test_palavras_inglesas_fora_de_cta_nao_contam(self):
        r = self.analisar("I like this. The follow up is in the comment section "
                          "and market share grew.")
        self.assertNotIn("pedidos de ação", r.stdout)

    def test_ctas_em_ingles_sao_detectados(self):
        r = self.analisar("Subscribe now. Follow me for more. Comment below.")
        self.assertIn("3 pedidos de ação", r.stdout)

    def test_curta_como_adjetivo_nao_e_cta(self):
        r = self.analisar("Uma frase curta. Salva isto. Comenta aqui.")
        self.assertNotIn("pedidos de ação", r.stdout)

    def test_curta_como_pedido_e_cta(self):
        r = self.analisar("Curta o vídeo. Salva isto. Comenta aqui.")
        self.assertIn("3 pedidos de ação", r.stdout)


class RoteiroComMarcacoes(Base):
    ROTEIRO = ("# Roteiro de vinte palavras que não são fala\n\n"
               "> alvo 70 s · vertical 9:16\n"
               "Placar: janelas.\n\n"
               "## CENA 01 — Gancho\n"
               "[VISUAL: homem na janela] [CÂMERA: close]\n"
               "NARRAÇÃO: Esse homem tapa\n"
               "[SOM: tijolo]\n"
               "a própria janela.\n\n"
               "## CENA 02 — Truque\n"
               "NARRAÇÃO: \"Que janela?\"\n\n"
               "## Fontes\n"
               "Livro de história econômica.\n")

    def test_conta_so_a_narracao(self):
        r = self.analisar(self.ROTEIRO)
        self.assertIn("Palavras faladas: 8\n", r.stdout)

    def test_gancho_atravessa_a_marcacao(self):
        r = self.analisar(self.ROTEIRO)
        self.assertIn('"Esse homem tapa a própria janela"', r.stdout)

    def test_rotulo_aceita_negrito_e_outros_nomes(self):
        for rotulo in ("**NARRAÇÃO:**", "NARRADOR:", "Narração:", "FALA:", "LOCUÇÃO:"):
            with self.subTest(rotulo=rotulo):
                r = self.analisar(f"Título solto\n{rotulo} Uma frase.\n")
                self.assertIn("Palavras faladas: 2\n", r.stdout)

    def test_colchetes_nao_sao_fala_em_nenhum_formato(self):
        for texto in ("Uma frase [PROVA NECESSÁRIA: fonte].",
                      "| Tempo | Fala |\n|---|---|\n| 0s | [pausa] Uma frase. |"):
            with self.subTest(texto=texto):
                self.assertIn("Palavras faladas: 2\n", self.analisar(texto).stdout)

    def test_texto_de_link_continua_sendo_fala(self):
        r = self.analisar("Veja [a fonte](exemplo).")
        self.assertIn("Palavras faladas: 4\n", r.stdout)


class TamanhoDoGancho(Base):
    OITO = "Um dois três quatro cinco seis sete oito. Fim."
    NOVE = "Um dois três quatro cinco seis sete oito nove. Fim."

    def test_gancho_que_cabe_em_3s_passa(self):
        self.assertNotIn("gancho longo", self.analisar(self.OITO).stdout)

    def test_gancho_acima_de_3s_gera_dica_de_ritmo(self):
        saida = self.analisar(self.NOVE).stdout
        self.assertIn("DICA de ritmo: gancho longo", saida)
        self.assertIn("não prevê retenção", saida)
        self.assertNotIn("AVISO: gancho", saida)

    def test_limite_acompanha_a_velocidade_da_fala(self):
        self.assertNotIn("gancho longo",
                         self.analisar(self.NOVE, "--pps", "3").stdout)


class EntradasInvalidas(Base):
    def test_velocidade_invalida(self):
        for valor in ("0", "-1", "nan", "inf"):
            with self.subTest(valor=valor):
                self.assertErroLimpo(self.analisar("Oi. Teste.", f"--pps={valor}"))

    def test_arquivo_inexistente(self):
        self.assertErroLimpo(rodar(RAIZ / "nao-existe.md"))

    def test_arquivo_vazio(self):
        self.assertErroLimpo(self.analisar(""))

    def test_arquivo_que_nao_e_utf8(self):
        with tempfile.TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / "latin1.txt"
            arquivo.write_bytes("Você saiu.".encode("latin-1"))
            self.assertErroLimpo(rodar(arquivo))


if __name__ == "__main__":
    unittest.main()

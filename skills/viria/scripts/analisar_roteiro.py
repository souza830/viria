#!/usr/bin/env python3
"""Checagem mecânica de um roteiro falado (Viria).

Não mede qualidade nem prevê viralização. Mede o que é contável:
palavras, duração estimada, tamanho da primeira frase (gancho),
variação de frases, clichês conhecidos e CTAs empilhados.
O julgamento de promessa, prova e adaptação é do QA da SKILL.md.

Uso: python3 analisar_roteiro.py roteiro.txt [--pps 2.5]
Aceita .txt/.md em UTF-8. Se houver tabela Markdown com coluna "Fala",
só essa coluna é medida e o resto do arquivo é ignorado. Sem ela, se
houver rótulo "NARRAÇÃO:" (ou NARRADOR, LOCUÇÃO, FALA), mede do rótulo
até o próximo título (#). Sem nenhum dos dois, o texto inteiro é medido,
exceto títulos e outras tabelas: nesse caso o arquivo deve conter só a
fala. Marcações entre colchetes, como [VISUAL: ...], nunca são fala.
Sai com código 2 se a entrada for inválida ou não tiver fala.
"""
import argparse
import math
import re
import sys
from pathlib import Path

CLICHES = [
    "prepare-se", "você não vai acreditar", "voce nao vai acreditar",
    "neste vídeo", "neste video", "você sabia que", "voce sabia que",
    "desbloqueie", "jornada incrível", "game changer", "mergulhe fundo",
    "no mundo de hoje", "é importante ressaltar", "sem mais delongas",
    "oi gente", "fala galera, tudo bem", "antes de começar",
    "you won't believe", "in this video", "did you know",
    "unlock your", "game-changer", "let's dive in",
]
# Uma entrada por ação: formas do mesmo verbo contam uma vez. Palavras
# ambíguas ("like", "share", "curta") só contam em construção de pedido.
CTAS = {
    "curtir": r"\bcurte\b|\bcurta\s+(?:o|este|esse|aí|e)\b"
              r"|\b(?:deixa|deixe|dá|dê)\s+(?:o|um|seu|teu)\s+like\b"
              r"|\b(?:hit|smash)\s+(?:the\s+)?like\b|\blike\s+and\b",
    "comentar": r"\bcoment[ae]\b|\bcomment\s+below\b|\bleave\s+a\s+comment\b",
    "compartilhar": r"\bcompartilh[ae]\b|\bshare\s+(?:this|it)\b",
    "enviar": r"\bmand[ae]\b|\benvi[ae]\b|\bsend\s+(?:this|it)\b",
    "seguir": r"\bsegue\b|\bsiga\b|\bfollow\s+(?:me|us|for)\b",
    "salvar": r"\bsalv[ae]\b|\bsave\s+(?:this|it)\b",
    "clicar": r"\bcli(?:ca|que)\b|\blink\s+na\s+bio\b|\blink\s+in\s+bio\b",
    "inscrever": r"\binscrev[ae]\b|\bsubscribe\b",
}
SEGUNDOS_DO_GANCHO = 3
MARCACAO = re.compile(r"\[[^\]\n]*\](?!\()")  # [VISUAL: ...], mas não [link](url)
ROTULO = re.compile(r"[*_]*(?:narraç[ãa]o|narradora?|locuç[ãa]o|fala)[*_]*:[*_\s]*",
                    re.IGNORECASE)


def extrair_fala(texto: str) -> tuple[str, int]:
    """Devolve a fala e o número de tabelas com coluna Fala."""
    corrido, narrado, falas, tabelas = [], [], [], 0
    coluna, em_tabela, narrando = None, False, False
    for linha in MARCACAO.sub(" ", texto).splitlines():
        linha = linha.strip()
        if not linha.startswith("|"):
            em_tabela = False
            if linha.startswith("#"):
                narrando = False
                continue
            if rotulo := ROTULO.match(linha):
                narrando = True
                linha = linha[rotulo.end():]
            if linha:
                corrido.append(linha)
                if narrando and not linha.startswith(">"):
                    narrado.append(linha)
            continue
        celulas = [c.strip() for c in linha.removeprefix("|").removesuffix("|").split("|")]
        if not em_tabela:
            em_tabela = True
            coluna = next((i for i, c in enumerate(celulas)
                           if re.match(r"\W*fala\b", c, re.IGNORECASE)), None)
            tabelas += coluna is not None
            continue
        if coluna is None or all(re.fullmatch(r":?-+:?", c) for c in celulas):
            continue
        if coluna < len(celulas) and celulas[coluna]:
            falas.append(celulas[coluna])
    return " ".join(falas if tabelas else narrado or corrido), tabelas


def velocidade(valor: str) -> float:
    pps = float(valor)
    if not (math.isfinite(pps) and pps > 0):
        raise argparse.ArgumentTypeError("use um número maior que zero")
    return pps


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("arquivo")
    ap.add_argument("--pps", type=velocidade, default=2.5,
                    help="palavras por segundo da narração (padrão 2.5)")
    args = ap.parse_args()

    try:
        texto = Path(args.arquivo).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as erro:
        print(f"ERRO: não foi possível ler {args.arquivo}: {erro}", file=sys.stderr)
        return 2
    fala, tabelas = extrair_fala(texto)
    palavras = re.findall(r"[\wÀ-ÿ']+", fala)
    if not palavras:
        print("ERRO: nenhuma fala encontrada. Preencha a coluna \"Fala\" da tabela "
              "ou passe um arquivo só com a fala.", file=sys.stderr)
        return 2
    if tabelas > 1:
        print(f"AVISO: {tabelas} tabelas com coluna Fala somadas — "
              "para medir uma versão, deixe só a tabela dela no arquivo.")
    frases = [f.strip() for f in re.split(r"[.!?…]+", fala) if f.strip()]
    tamanhos = [len(re.findall(r"[\wÀ-ÿ']+", f)) for f in frases]
    baixo = fala.lower()

    print(f"Palavras faladas: {len(palavras)}")
    print(f"Duração estimada: {len(palavras) / args.pps:.1f}s a {args.pps} palavras/s")
    if frases:
        print(f"Primeira frase (gancho): {tamanhos[0]} palavras — \"{frases[0][:110]}\"")
        limite = math.ceil(args.pps * SEGUNDOS_DO_GANCHO)
        if tamanhos[0] > limite:
            print(f"  DICA de ritmo: gancho longo; em ~{SEGUNDOS_DO_GANCHO}s cabem {limite} "
                  f"palavras a {args.pps} palavras/s. Confira se a tensão aparece cedo; "
                  "o tamanho sozinho não prevê retenção.")
    if tamanhos:
        media = sum(tamanhos) / len(tamanhos)
        print(f"Frases: {len(frases)} · média {media:.1f} palavras · maior {max(tamanhos)} · menor {min(tamanhos)}")
        if max(tamanhos) - min(tamanhos) < 5 and len(frases) > 4:
            print("  AVISO: frases todas do mesmo tamanho — varie ritmo (longa constrói, curta bate).")
        longas = sum(1 for t in tamanhos if t > 25)
        if longas:
            print(f"  AVISO: {longas} frase(s) com +25 palavras — risco de travar na fala e perder retenção.")
    achados = [c for c in CLICHES if c in baixo]
    if achados:
        print("Clichês/aberturas proibidas encontrados:", ", ".join(sorted(set(achados))))
    ctas = [acao for acao, padrao in CTAS.items() if re.search(padrao, baixo)]
    if len(ctas) > 2:
        print(f"AVISO: {len(ctas)} pedidos de ação ({', '.join(ctas)}) — CTA deve ser único; confira se são pedidos mesmo.")
    numeros = re.findall(r"\d+[\d.,]*\s?%?", fala)
    print(f"Números citados (conferir fonte de cada um): {', '.join(numeros) if numeros else 'nenhum'}")
    perguntas = fala.count("?")
    print(f"Perguntas no texto: {perguntas} (loop/pergunta final contam a favor se forem pagas)")
    print("\nIsto é checagem mecânica. Rode o QA 0-100 da SKILL.md para promessa, prova, retenção e adaptação.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

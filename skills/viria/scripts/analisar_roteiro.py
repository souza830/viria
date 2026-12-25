#!/usr/bin/env python3
"""Checagem mecânica de um roteiro falado (Viria).

Não mede qualidade nem prevê viralização. Mede o que é contável:
palavras, duração estimada, tamanho da primeira frase (gancho),
variação de frases, clichês conhecidos e CTAs empilhados.
O julgamento de promessa, prova e adaptação é do QA da SKILL.md.

Uso: python3 analisar_roteiro.py roteiro.txt [--pps 2.5]
Aceita .txt/.md; linhas de tabela Markdown têm só a coluna de fala
considerada quando a linha começa com '|' (2ª célula). Sem tabela,
usa o texto inteiro, ignorando títulos (#) e linhas de metadado.
"""
import argparse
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
CTAS = ["curte", "comenta", "compartilha", "segue", "salva",
        "clica", "link na bio", "like", "comment", "share",
        "follow", "subscribe", "inscreva-se"]


def extrair_fala(texto: str) -> str:
    falas = []
    for linha in texto.splitlines():
        linha = linha.strip()
        if not linha or linha.startswith("#"):
            continue
        if linha.startswith("|"):
            celulas = [c.strip() for c in linha.strip("|").split("|")]
            if len(celulas) >= 2 and celulas[1] and set(celulas[1]) - {"-", " "}:
                if celulas[1].lower() not in ("fala (exata)", "fala"):
                    falas.append(celulas[1])
            continue
        falas.append(linha)
    return " ".join(falas)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("arquivo")
    ap.add_argument("--pps", type=float, default=2.5,
                    help="palavras por segundo da narração (padrão 2.5)")
    args = ap.parse_args()

    texto = Path(args.arquivo).read_text(encoding="utf-8")
    fala = extrair_fala(texto)
    palavras = re.findall(r"[\wÀ-ÿ']+", fala)
    frases = [f.strip() for f in re.split(r"[.!?…]+", fala) if f.strip()]
    tamanhos = [len(re.findall(r"[\wÀ-ÿ']+", f)) for f in frases]
    baixo = fala.lower()

    print(f"Palavras faladas: {len(palavras)}")
    print(f"Duração estimada: {len(palavras) / args.pps:.1f}s a {args.pps} palavras/s")
    if frases:
        print(f"Primeira frase (gancho): {tamanhos[0]} palavras — \"{frases[0][:110]}\"")
        if tamanhos[0] > 18:
            print("  AVISO: gancho longo; tensão precisa caber em ~3s (7-9 palavras) ou vir em duas frases curtas.")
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
    ctas = [c for c in CTAS if re.search(rf"\b{re.escape(c)}\b", baixo)]
    if len(ctas) > 2:
        print(f"AVISO: {len(ctas)} pedidos de ação ({', '.join(ctas)}) — CTA deve ser único.")
    numeros = re.findall(r"\d+[\d.,]*\s?%?", fala)
    print(f"Números citados (conferir fonte de cada um): {', '.join(numeros) if numeros else 'nenhum'}")
    perguntas = fala.count("?")
    print(f"Perguntas no texto: {perguntas} (loop/pergunta final contam a favor se forem pagas)")
    print("\nIsto é checagem mecânica. Rode o QA 0-100 da SKILL.md para promessa, prova, retenção e adaptação.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

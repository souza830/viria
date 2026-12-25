# Viria — roteiros que prendem, para qualquer público

Skill universal para qualquer IA escrever, adaptar, diagnosticar e
otimizar **roteiros que prendem atenção e geram ação** — vídeo curto
ou longo, anúncio, UGC, VSL, live, podcast, carrossel ou apresentação
— para qualquer público, idioma, registro formal ou informal,
cultura e crença.

O princípio: **ninguém assiste a um roteiro; assiste a uma promessa
sendo paga em parcelas.** Cada frase tem um único trabalho — fazer a
próxima frase ser assistida. A Viria obriga a IA a declarar objetivo,
público, promessa verificável e prova antes de escrever, montar o
mapa de retenção antes das frases, e rodar um QA calibrado por
evidência externa antes de entregar.

Nenhum roteiro garante viralização. A Viria maximiza a probabilidade
com estrutura testável — e proíbe nota inflada: pré-publicação, o QA
tem teto 90; sem benchmark do mesmo formato, teto 85; 91–100 só com
dados reais comparados à mediana do próprio canal.

## O que tem aqui

```
skills/viria/
  SKILL.md                        núcleo operacional: pipeline em 10
                                  etapas, regras, calibração externa,
                                  rubrica de QA com tetos anti-inflação
  references/
    manual-completo.md            atenção, retenção segundo a segundo,
                                  adaptação, anúncio, métricas, iteração
    ganchos-e-estruturas.md       24 modelos de gancho, 8 estruturas
                                  mestras, re-ganchos, viradas, CTAs
    evidencias-e-calibracao.md    pesquisa em plataformas, estudos com
                                  amostra, benchmarks +1M, fóruns e
                                  redes sociais; hierarquia de evidência
  templates/
    roteiro.md                    roteiro em tabela tempo|fala|visual|
                                  texto na tela|função + QA + teste A/B
    briefing-roteiro.json         briefing estruturado
  scripts/
    analisar_roteiro.py           checagem mecânica: palavras, duração,
                                  gancho, clichês, CTAs empilhados
examples/
  roteiro-comparado-inversao-de-culpa.md
                                  roteiro comparado com vídeos
                                  acima de 1M de views, recalibrado após
                                  pesquisa externa (QA 87 → 78 → v2 84)
```

## Como usar

**Agente com skills (Muse, Claude Code e similares):** copie
`skills/viria/` para a pasta de skills do seu agente. Ela dispara em
pedidos de roteiro, gancho, retenção, copy falada, anúncio em vídeo,
localização de roteiro ou diagnóstico de vídeo que não reteve.

**Qualquer IA de chat:** cole o conteúdo de `skills/viria/SKILL.md`
no início da conversa e peça o roteiro informando tema, público,
formato/duração, idioma e registro. Para calibração completa, cole
também `references/evidencias-e-calibracao.md`.

**Checagem mecânica de um texto:**

```bash
python3 skills/viria/scripts/analisar_roteiro.py roteiro.txt --pps 2.5
```

Aceita três formatos: tabela (mede só a coluna "Fala"), roteiro com
rótulo `NARRAÇÃO:` e marcações como `[VISUAL: …]`, ou um arquivo que
contenha apenas a fala.

**Testes dos scripts:**

```bash
python3 -m unittest discover tests
```

## Regras de ouro

1. Objetivo único e métrica declarados antes da primeira frase.
2. Promessa verificável, paga por completo — curiosidade sem
   pagamento destrói o próximo vídeo.
3. Gancho em três canais: fala, imagem e texto na tela legível no mudo.
4. Mapa de beats antes das frases; no máximo 2–3 loops abertos.
5. Concreto vence abstrato: cena, nome, número verdadeiro, objeto.
6. Idioma é transcriação, não tradução; registro formal/informal é
   declarado e obedecido; crença do público é ponte, nunca deboche
   nem alavanca de venda.
7. Nada de número, depoimento ou escassez inventados — falta prova,
   marca-se `[PROVA NECESSÁRIA]`.
8. Para alcance, o fim desenha envio a pessoa nomeável ou
   salvamento consultável; comentário é objetivo de comunidade.
9. Benchmark de outro formato/canal gigante valida demanda, não
   execução — e a nota de QA respeita os tetos anti-inflação.
10. Um teste muda uma variável. Sem teste, opinião sobre roteiro é chute.

## Licença

MIT — use, adapte e publique suas versões.

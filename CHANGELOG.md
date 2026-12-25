# Changelog

## Não lançado

- Texto do gancho na tela tem uma regra só: frase de 3–7 palavras,
  legível no mudo. Antes, SKILL.md e catálogo de ganchos divergiam.
- Final do vídeo curto depende do objetivo: envio ou salvamento para
  alcance, loop para conclusão, pergunta para comunidade.
- Exemplo passa de "validado" para "comparado": não há dado de
  publicação. Arquivo renomeado.
- `analisar_roteiro.py`: acha a coluna "Fala" pelo cabeçalho e ignora o
  resto do arquivo; reconhece mais formas de CTA e menos falsos
  positivos em inglês; limite do gancho segue `--pps`; entrada inválida
  ou sem fala sai com código 2.
- `analisar_roteiro.py`: lê roteiro com rótulo `NARRAÇÃO:` e ignora
  marcações entre colchetes.
- "Gancho longo" vira dica de ritmo: o tamanho sozinho não prevê
  retenção.
- Recap final vira teste, e dado do próprio canal vence estudo externo.
- Testes automatizados e GitHub Actions.

## 1.1.0 — 2026-12-25

Recalibração após pesquisa externa (redes sociais, fórum de
criadores, blogs, dados de plataforma, estudo com 1.272 vídeos
curtos, Buffer 1,1M TikToks, Berger & Milkman 2012):

- Nova referência `evidencias-e-calibracao.md`: hierarquia de
  evidência, achados que mudam a escrita e tetos anti-inflação do QA.
- SKILL.md ganha a seção "Calibração externa obrigatória": texto de
  gancho na tela como frase legível no mudo, primeiro frame concreto,
  lista dentro da história, envio > comentário para alcance, arco de
  ativação emocional, voz especificada, saturação e originalidade.
- Rubrica de QA com tetos: pré-publicação 90; sem benchmark do mesmo
  formato 85; sem primeiro frame/texto/cortes especificados 80.
- Exemplo real recalibrado: roteiro de inversão de culpa validado
  contra vídeos +1M, QA 87 autoavaliado → 78 recalibrado → v2 84.

## 1.0.0 — 2026-12-25

Primeira versão: pipeline em 10 etapas, adaptação por público,
idioma (transcriação), registro formal/informal e crenças, estruturas
por formato (short, longo, anúncio, UGC, VSL, live, podcast,
carrossel), catálogo de 24 ganchos e 8 estruturas, manual completo,
templates e analisador mecânico de roteiro.

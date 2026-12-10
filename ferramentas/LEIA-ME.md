# Ferramentas (correm no computador, não fazem parte do site)

Requisitos: Python 3 com Pillow, `pip install qrcode websocket-client`, e Google Chrome.

| Script | O que faz |
|---|---|
| `gerar_cartas.py` | Gera as imagens das cartas em `../fotos/` e o `manifesto.json` (ordem dos alvos) |
| `compilar_todas.py` | Compila todas as imagens do manifesto em `../targets.mind` (MindAR no Chrome headless) |
| `testar_todas.py` | Testa o reconhecimento de cada carta com uma câmara simulada (direita e rodada 180°) |

`folha.png` mostra todas as cartas; `resultados-teste.txt` tem o resultado do teste de 10/12/2026.

## Conclusões do teste (35 cartas)
- 16/35 reconhecidas sem falhas: as temáticas, a carta de teste, os 10, Ás de Ouros/Espadas, Joker a cores.
- Figuras de naipes diferentes confundem-se entre si (o MindAR trabalha em tons de cinzento).
- 4, 6 e Ás de Copas têm pouco detalhe: não são reconhecidos.
- Próximo passo proposto: baralho próprio, com índices de carta nos cantos e ilustração única no centro.

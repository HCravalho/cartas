# Cartas — Escape Room em Realidade Aumentada

Site para telemóvel: o jogador aponta a câmara para cartas de jogar e recebe pistas.
Publicado em https://hmcarvalho.github.io/cartas/

Tecnologia: [MindAR](https://github.com/hiukim/mind-ar-js) (reconhecimento de imagem) + A-Frame. Sem servidor, só ficheiros estáticos.

## Ficheiros

| Ficheiro | Para quê |
|---|---|
| `index.html` | Página do jogo |
| `cartas.js` | **Configuração**: cartas, pistas e mensagem final (é aqui que se edita o jogo) |
| `app.js` | Lógica: reconhecimento, progresso, ecrã final |
| `estilo.css` | Aspeto |
| `targets.mind` | Alvos de reconhecimento, gerados a partir das fotos |
| `fotos/` | Fotos originais das cartas |

## Adicionar / trocar cartas

1. Fotografa cada carta de frente, bem iluminada, sem reflexos, recortada à volta da carta. Guarda em `fotos/`.
2. Abre o compilador do MindAR: https://hiukim.github.io/mind-ar-js-doc/tools/compile
3. Carrega as fotos **pela mesma ordem** em que aparecem em `cartas.js`.
   - O compilador mostra os pontos detetados em cada imagem: poucos pontos = carta mal reconhecida.
4. Clica em *Start*, depois *Download* e guarda o ficheiro como `targets.mind` na raiz do projeto.
5. Edita `cartas.js` (nome, pista e cor de cada carta).

## Testar

A câmara só funciona em HTTPS, por isso o mais simples é testar no GitHub Pages depois de enviar.
O progresso fica guardado no telemóvel; o botão ↺ apaga-o.

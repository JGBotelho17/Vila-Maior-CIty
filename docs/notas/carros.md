# Carros
19 carros e uma moto. O índice é o de `--carro N` nos testes (variável `CARRO`), pela ordem de `CARROS` em `jogo/codigo/garagem.gd`:

| Índice | id | Carro | Preço | Nível |
|---|---|---|---|---|
| 0 | `vale` | A 180 W176 | 8000 € | 2 |
| 1 | `clio` | Renault Clio 1.2 16V | 1500 € | 1 |
| 2 | `corsaa` | Opel Corsa 1.2i | 900 € | 1 |
| 3 | `punto` | Fiat Punto HGT 1.8 | 4500 € | 2 |
| 4 | `serie1` | BMW 118d | 6000 € | 2 |
| 5 | `golf` | Volkswagen Golf GTI 1.8 Turbo | 6500 € | 2 |
| 6 | `leon` | Seat Leon FR 2.0 TDI | 7500 € | 2 |
| 7 | `turbo` | Vale Turbo 4 | 9500 € | 3 |
| 8 | `deriva` | Vale Deriva | 13500 € | 4 |
| 9 | `s2000` | Honda S2000 | 18500 € | 5 |
| 10 | `a45` | A 45 AMG W176 | 24000 € | 5 |
| 11 | `m2` | BMW M2 | 27000 € | 6 |
| 12 | `r34` | Nissan Skyline GT-R R34 | 29000 € | 6 |
| 13 | `estrela` | Estrela GT | 34000 € | 7 |
| 14 | `lancia` | Lancia Delta Rali | 38000 € | 7 |
| 15 | `corsa` | Estrela Corsa | 62000 € | 9 |
| 16 | `canidio` | Honda Civic Canidio | 0 € | 1 |
| 17 | `mini` | Mini Cooper D | 6200 € | 2 |
| 18 | `polo` | Volkswagen Polo 1.4 TDI | 3200 € | 1 |
| 19 | `ktm` | KTM 450 EXC, moto | já é de todos | 1 |

O Mini sai de `tools/build_mini.py modelo.glb jogo/carros/mini/mini.glb` (o modelo do Sketchfab não está no repositório; as riscas são chapa preta e não mudam com a cor). O Polo sai de `tools/build_polo.py jogo/carros/polo/polo.glb`, sem precisar do modelo.

## A moto
- `tools/build_mota.py modelo.bin jogo/carros/ktm/ktm.glb` endireita o modelo do Sketchfab, separa as peças e junta o piloto de `tools/piloto_motocross.py`. O modelo original e os dados do MakeHuman não estão no repositório; o cabeçalho do guião diz onde os ir buscar.
- O original vinha encostado ao descanso, 3,5° deitado e com o guiador virado. Era por isso que as rodas abanavam: rodavam em volta de um eixo que não era o delas. O guião para com erro se uma roda ficar descentrada.
- O piloto tem 7 poses que se misturam (`parado`, `guia_*`, `tronco_*`). As mãos seguem os punhos em todas. Na primeira pessoa só se veem os braços e as pernas (`membros`).
- `"mota": true` em `dados.json` liga a física própria. `olhos`, `olhar` e `camara` afinam as câmaras. Não leva jantes, peças nem pintura.

## Juntar um carro
1. **Licença primeiro.** Confirma a licença, a descrição, a página do autor e os comentários do modelo, e vê se não foi tirado de outro jogo. Foram recusados modelos de Ddiaz Design, Merc_TV, szymonpasterczyk, niev, lsshikoku, DRIVER-FIRE e SidewalkNZ; Max-7215 pede autorização por escrito.
2. Modelo de outra pessoa: `tools/import_car.py modelo.glb tools/carro_X.json jogo/carros/X/X.glb` (copia um `carro_*.json`). De raiz: copia `build_serie1.py` (5 portas) ou `build_canidio.py` ou `build_corsaa.py` (3 portas) e a função do carro em `interiores.py`. Precisam de `bpy`.
3. `dados.json` com a física: copia o de um carro parecido e muda os números, com a fonte em `_fontes`. `terra` dá aderência fora do asfalto, `solta` regula como a traseira se solta.
4. Linha em `CARROS` do `tools/build_pecas.py` e corre-o, para as peças da garagem. Vê imagens de frente, de trás e das pontas das saias: os testes não apanham peças soltas.
5. Linha em `CARROS` de `jogo/codigo/garagem.gd` e no stand certo em `locais.gd`. O segundo carro da lista do stand é o que o teste compra: não pode ser o Clio.
6. Lugares nas garagens (`GARAGENS`) têm de dar para todos os carros.
7. Motor próprio: `MOTORES` em `tools/build_sounds.py` e `python tools/motor.py NOME`, `TIPOS` em `som.gd` e a chave `som` em `dados.json`. O teste `som` falha se dois carros partilharem motor.
8. Limites do carro em `LIM`, em `teste.gd`; `docs/LICENCAS.md`; e `CREDITOS` em `menus.gd` se for de outra pessoa.

## Formato
- Roda: nó `roda/roda_malha`, face de fora em +X, centro na origem; materiais `pneu*` e `jante*`; nó `travao` à parte.
- O jogo só mostra a frente das faces. Frinchas no forro resolvem-se com o avesso da chapa (material `fundo_chapa`). Quadrante transparente quer dizer normais ao contrário.
- Jantes: 9 modelos de `tools/build_jantes.py`, o tamanho mede-se sozinho. Índices de modelos, cores e acabamentos ficam gravados nos jogos: acrescenta só no fim.
- Peças, películas e jantes são só aspeto.
- BMW 118d (`build_serie1.py`): a traseira segue fotografias da Wikimedia do 116d, 118d e 120d, só vistas. Degrau do para-choques a z = .59, matrícula a .38, tampa até .62, uma só ponteira. As matérias `farolim` e `faixa_clara` não acendem; só as `luz_*`. Não chames `refletor` a uma matéria do para-choques: `build_pecas.py` deixa-a à vista e abre um buraco nos para-choques da garagem.

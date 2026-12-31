# Pausa no Jardim Bar: desenho e plano

**Porquê:** o dono do projeto quer entrar na esplanada do Jardim Bar (Canedo), sentar-se a uma mesa e fumar um cigarro enquanto bebe um expresso. É um momento de descanso: sem prémio nem castigo.

## Como se joga
1. Carro parado a menos de 30 m da esplanada, sem trabalho, prova ou fuga: aparece "F para sair".
2. A pé, na primeira pessoa: W A S D ou setas, Shift anda depressa, rato olha. Só até 35 m da esplanada. F junto ao carro entra; R volta ao carro de qualquer sítio (nunca se fica preso).
3. F junto a uma das 12 cadeiras: sentar. F pede o expresso (1 €; o dinheiro do jogo só tem euros inteiros). R levanta.
4. Botão esquerdo ou Espaço: um gole (seis por chávena). Botão direito ou C: uma passa (doze por cigarro; a primeira acende). Veem-se só as mãos, com vapor e fumo.
5. A hora continua a passar. F levanta depois de pedir. Só se volta a pedir ao sentar outra vez.

## Fora disto
Andar a pé no resto do mapa, empregado e clientes, porta e letreiro (obrigam a gerar o mapa), efeitos na saúde ou no dinheiro além do café.

## Abordagens
- **A pé, só na zona (escolhida pelo dono do projeto):** entra-se mesmo na esplanada, sem preparar o mapa inteiro para peões.
- Direto do carro para a cadeira: menos trabalho, mas não se entra na esplanada.
- A pé em todo o lado: muito mais trabalho, e os peões ficaram para o fim.

## Decisões técnicas
- `jogo/codigo/esplanada.gd` (`class_name Esplanada`) tem tudo; `principal.gd` só lhe passa as teclas, a câmara e o fim. O carro fica travado, com o motor desligado.
- A posição vem da placa "JARDIM BAR" em `mapa.json`, por isso acompanha um mapa novo. Sem placa, não há pausa. As medidas das mesas são as de `tools/canedo.py`.
- Paredes, muros e pilares: colisões do mapa. Mesas, cadeiras e guarda não têm colisão no mapa: são retângulos em `esplanada.gd`.
- Menu inicial, carregar, jogo novo, teletransporte e reboque passam por `_estado(false)`, que acaba a pausa.
- Sons sintetizados por `tools/build_cafe.py`, só com a biblioteca normal do Python.
- Materiais novos em `aquecer.gd`.

## Plano
- [x] Teste `esplanada` em `jogo/testes/teste_esplanada.gd`, incluído nos rápidos
- [x] Sair, andar, chocar com mesas e paredes, voltar ao carro
- [x] Sentar, pedir, beber, fumar, levantar
- [x] Sons, avisos no ecrã, lista de controlos e LEIA-ME
- [x] Imagens no PC com placa gráfica, FPS e testes rápidos

## O que pode correr mal, e fica testado
- Ficar preso a pé, ou o carro andar sozinho enquanto se está fora.
- Atravessar mesas, a guarda ou a parede.
- Carregar outro jogo sentado e ficar com a câmara na esplanada.
- Pedir sem dinheiro, ou pagar duas vezes.
- Sair do carro a meio de um trabalho com tempo.

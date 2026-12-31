# Jogo: trabalhos, provas, oficinas, menus e sons
Nomes, preços, prémios, falas e percursos são inventados e podem ser afinados. As decisões do dono do projeto estão assinaladas.

## Oficinas, stands e gasolina (`locais.gd`)
Decidido: não se altera o carro no meio da estrada, cada oficina tem a sua especialidade, gasolina só nas bombas ou por reboque quando acaba.
- Vila Maior: pinturas, vistas no carro antes de comprar. Lobão: pinturas, ailerons, para-choques e saias. Larvão: centralina, nitro, detetor de radares e vidros escuros. Fornos: motor, travões, suspensão. Zé MecanicoMunito, ao fundo da Rua de Caracas, em Canedo (identificador `of_fonte`, por ter estado no Alto da Fonte): o mesmo que Larvão e Fornos juntos, mais ailerons, para-choques e saias. BP de Gião: pneus e jantes num compartimento da lavagem; abastece-se ao lado das bombas, debaixo da cobertura. Stands: Canedo (dia a dia) e Gião (desportivos).
- A gasolina gasta 4 vezes mais do que na realidade; o reboque custa 40 € mais 10 €/km, a crédito se faltar dinheiro.
- As posições em `locais_jogo` do `mapa.json` ganham às da tabela de `locais.gd`. `locais lista` diz se um lugar ficou tapado; `locais procura` propõe outros. Vê sempre uma imagem de cima: um lugar livre pode ser um quintal.

## Provas e eventos (`provas.gd`, `eventos.gd`, `copiloto.gd`, `fantasma.gd`)
- Partidas a mais de 25 m dos radares e a mais de 24 m de outras marcas e garagens, senão a tecla F abre a errada.
- Num arranque o percurso continua depois da meta, senão o adversário para em cima dela.
- O tema da noite conta a partir do meio-dia, para não mudar à meia-noite.
- O condutor automático só vai limpo em terra com `RITMO=.68` a `.8`.
- Nas corridas, R procura um sítio sem carros (`_sitio_livre`).

## Missões e GNR (`missoes.gd`, `perseguicao.gd`, `rebocado.gd`)
Em pausa por decisão do dono do projeto. Sete missões; as do Mário das Casas dão a segunda garagem. Do Mário só se usa o nome próprio: nada de telefone, apelido ou empresa. Os carros da GNR têm de nascer separados, travar antes do jogador e voltar à rua se escorregarem.

## Pausa no Jardim Bar (`esplanada.gd`)
Pedida pelo dono do projeto: sair do carro, entrar a pé na esplanada, sentar, expresso e cigarro. Só pelo momento: sem prémio nem castigo. A pé só até 35 m da esplanada.
- O sítio vem da placa "JARDIM BAR" do `mapa.json`; mesas, cadeiras e guarda repetem as medidas de `_jardim` em `tools/canedo.py`. Se mudares lá, muda aqui.
- As mesas e a guarda não têm colisão no mapa: são os retângulos `tapos`. O resto vem das colisões do mapa.
- `principal._estado(false)` acaba sempre a pausa, para nenhum salto de sítio deixar a câmara na esplanada.
- A senhora que traz o café (`senhora.gd`, modelo de `tools/build_senhora.py`) foi pedida pelo dono do projeto. É inventada e não tem nome. Sai pela porta de fitas, que é feita em `senhora.gd` e não está no mapa, e anda por pontos fixos entre as cadeiras (`caminho`). Se mudares as mesas, corre o teste.
- O fino (`fino.gd`, `cerveja.gdshader`, `copo.gdshader`) volta à base de cartão depois de cada gole: pedido do dono do projeto. O shader corta a cerveja por um plano horizontal, por isso ela fica direita com o copo inclinado. A espuma baixa com o tempo e deixa restos no vidro.
- Sentado: F café, E fino, R levanta. Um pedido novo só sai quando a senhora volta a entrar, e ela leva o vazio do mesmo tipo.
- `carro.esvaziar()` esconde o condutor ou o piloto enquanto se anda a pé. `principal.comando` diz se o último aparelho usado foi o comando; `principal.dica()` troca "F para" por "X para".
- Uma tecla nova entra em `_teclas()` (`principal.gd`), nunca lida à parte: assim o telemóvel cala-a quando se escreve e o teste `teclas` vê repetições.
- Sons: `tools/build_cafe.py`, sintetizados, sem pacotes. Teste: `esplanada`; imagens com ecrã: `--teste=esplanada fotos PASTA`.

## Operação stop (`operacao.gd`, `agente.gd`)
Pedida pelo dono do projeto. Só depois de beber finos: 6 a 35 s de condução, ao acaso. Quem para é abordado por um agente em cuecas (`tools/build_agente.py`), com um palhaço no distintivo; quem não para em 13 s com a GNR perto leva com o dedo do meio. No fim o carro da GNR faz marcha atrás a queimar pneu. Sem multa. O agente é inventado.

## Multas (`policia.gd`)
Cinco radares, 30 a 200 €; vermelho, 60 €. Sem multas em provas nem na fuga. Desliga-se em Definições.

## Telemóvel e entregas do dealer (`telemovel.gd`, `entregas.gd`)
Pedidos pelo dono do projeto. Personagens, alcunhas e falas inventadas; desenho original, sem imagens de fora.
- O telemóvel é desenhado por código, sem escala e com contornos de um píxel do ecrã, para ficar nítido em qualquer resolução. Não lhe ponhas `scale`.
- Aberto, tira as setas e o A do comando das ações de conduzir, e devolve-os ao fechar. A pausa, o mapa e a esplanada fecham-no ou não o deixam abrir (`pode_abrir`).
- Matrícula: guarda-se em `meus[carro].matricula` (`garagem.gd`, que recusa texto estragado) com traços, e escreve-se nas `chapas` de `carro.gd`. A chapa é `chapa.gd`: a imagem vazia vem de `tools/build_matricula.py`, as letras vão por cima e os traços aparecem como pontos. O telemóvel desenha-a com `Chapa.desenhar`. Enquanto se escreve, `_teclas_de_escrever` tira todas as teclas das ações do jogo: uma tecla nova tem de ser uma ação do `InputMap`, senão dispara a meio de uma palavra. Teste: `missoes matricula`; imagens: `missoes matricula_fotos`.
- `entregas.gd` usa o trabalho ativo de `trabalhos.gd` com `t = "dealer"`. O tempo só conta depois da recolha e para durante a fuga. A GNR é a mesma `Perseguicao` das missões; o fim passa por `missoes.fim_fuga`.
- Os quatro pontos de recolha estão em `Entregas.PONTOS`, longe das casas e na rede do GPS. `locais.zonas_livres` tira de lá as árvores. Se o mapa mudar, corre `missoes dealer_lista`.
- A entrega a meio fica gravada. Se gravares durante a fuga, a GNR volta 6 segundos depois de carregar.
- Testes: `missoes dealer_lista`, `dealer_a`, `dealer_b`, `dealer_falhar`, `dealer_gnr`, `dealer_gravar`, `telemovel` e `telemovel_peso`, cada um com `missoes` antes. Imagens, com ecrã: `missoes telemovel_fotos` e `missoes dealer_fotos`.

## Ecrãs (`menus.gd`, `mapa.gd`, `painel.gd`, `velocimetro.gd`, `minimapa.gd`, `guia.gd`)
- Estilo aprovado pelo dono do projeto (30/12/2026), mantém-no: fim de tarde, roxo escuro com degradê cor-de-rosa a laranja (`Tema.REALCE`, `Tema.SOL`, `Tema.NOITE`, `Tema.faixa()`), letra Barlow por `Tema.letra()`, linhas soltas com sinal no menu inicial e na pausa (`Cartao.linha()`), cartões no resto, barras de antes e depois (`FichaCarro`). O ambiente é o do GTA 6; nada de lá é copiado (logótipo, letra, imagens).
- O ecrã de carregamento (`paisagem.gd`) é desenhado por código uma só vez. O quadro da pausa (`ficha_pausa.gd`) só se desenha quando a página muda. Não ponhas desfoques nem animações permanentes nos menus: o jogo não pode ficar mais pesado.
- Pausa suave, pedida: Esc e mapa abrandam o tempo até parar. Suspenso quer dizer `time_scale` 0 e física desligada; o Godot continua a chamar `_physics_process` com dt 0, por isso não dividas por ele. Tempo real em `principal.dt_real`. `parado()` diz se o jogo está mesmo parado. Abre e fecha ecrãs com `_ecra()`.
- O texto dos cartões fica em `.text`: é o que os testes procuram.
- `ecras` confirma que os menus cabem.
- Réguas das definições: `guardar_def()` fica antes do `if f.is_valid(): f.call()`. Depois dele só corria na régua do volume geral, e as outras não ficavam gravadas.

## Sons (`som.gd` do carro, `ambiente.gd` da rua)
- `tools/build_sounds.py` gera quase tudo; `tools/extrair_motor.py` tira laços de motor de uma gravação. Os motores são sintetizados, menos o V8, que é uma gravação CC BY 4.0 com crédito obrigatório.
- Rádio do carro (`radio.gd`), pedido pelo dono do projeto, que o quer fácil de retirar: apaga `radio.gd`, `testes/teste_radio.gd` e `testes/radio_teste.bin`, a linha dele em `Som.preparar`, a função `radio` em `testes/teste.gd` e o nome em `tools/testar.py`. Só toca MP3. Acerta o volume de cada emissora (`NIVEL`) e baixa o motor e a rua com um amplificador nos canais deles (`BAIXA`) enquanto toca. Lê e descodifica num fio à parte; quem toca é o fio principal. O `HTTPClient` do Godot não serve: dá por vazias as respostas sem "Connection: close". Testes: `radio` (sem internet) e `radio real` (com internet).
- Derrapar: o dono do projeto pediu "mais arrastar e menos agudo".
- Fontes CC0 usadas em `docs/LICENCAS.md`. Não uses archive.org/details/car-engines: diz CC0, mas são clips sem autor nem origem.
- Falta uma gravação livre de um motor de 4 cilindros. Serve uma gravação própria, de telemóvel.
- Portagens (`portagens.gd`): `medir` corre antes de a rede de ruas ser feita (descobre as vias e baixa-lhes o limite para o GPS); `preparar` constrói; `passo` trata de barreiras, pagamento e multa. O trânsito para com `distancia`. Depois de começar a pagar, mexer um pouco o carro não recomeça a contagem. Teste: `portagens` (`lista`, `verde`, `paga`, `fura`, `isento`, `transito`).

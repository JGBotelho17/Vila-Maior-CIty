# Mapa
Coordenadas em metros, x para nascente e z para sul, no sistema EPSG:3763. Centro do mapa em (0, 0); **Vila Maior está à volta de x = -1536**. Usa `mundo.tam`, nunca números fixos.

## De onde vem
- Ruas, edifícios, sinais e moradas: Overture (OpenStreetMap, Microsoft, INE), em `dados/overture_grande/`. Os contactos dos estabelecimentos foram retirados.
- Relevo: Copernicus de 30 m, em `dados/relevo/`. Melhor só o LiDAR da DGT.
- Larguras, telhados, cores, árvores e chão: medidos nas Ortofotos 2021 da DGT com `tools/fotografia/` (ler o LEIA-ME de lá). Só as medidas estão no projeto, em `dados/medidas/`.
- Real: traçado, nomes, plantas, moradas, larguras. Estimado: alturas de muitos edifícios, fachadas, muros, tons.

## Código
`tools/build_map.py` chama os outros módulos. `bairros.py` liga os sítios feitos à mão (lista `OUTROS`): `centro`, `bar75`, `quinta`, `capelas`, `retorta`, `desporto`, `moradas`, `canedo`, `inha`, `lobao_centro`, `escolas_canedo`, `giao`, `oficinas` (que chama `oficina_caracas`, ao fundo da Rua de Caracas, e `oficina_lobao`, na Rua Principal 1575), `eleito`, `santarita`, `estadio_lobao`, `saniluz`, `sieta` (as duas lojas), `costinhas`, `canedo_sitios` (posto da GNR, capelas e igreja de Canedo), `gaeta` (casa em castelo, ponte, rio), `mato`. `preescolar.py` junta o detalhe do pré a `centro.py` e `marzido.py` é a casa 37, chamada por `locais.py`. Gerais: `ruas`, `fidelidade`, `natureza`, `equipamentos`, `agua`, `ilhas` (rotundas, ilhas e semáforos, tabela `SITIOS`), `jardins`, `passeios`, `autoestradas` (piso liso nas autoestradas e acessos), `folgas` (tira muros e casas da faixa de rodagem), `ordem` (mantém o aspeto das casas quando entram casas novas), `sitios` (lista do teletransporte).

## Mais uma rua com as casas como são
`dados/medidas/vistas.json`, lido por `tools/vistas.py`. Basta juntar linhas e gerar o mapa:
- `casas`: `[x, z, {cor, mat, pisos, garagem, porta, varanda...}]`, com o ponto dentro da casa.
- `muros`: `[[x, z], [x, z], {tipo, h, cor, topo, ferro}]`, dois pontos na frente da rua. Só entra se houver uma frente de terreno a menos de 5 m dos dois; senão o registo diz "muro sem frente". `nada` tira o muro.
- `novas`, `naves`, `recua`, `passeios`, `sem_mata`: explicados no topo de `vistas.py`.
- Cores e materiais aceites: listas `CORES`, `MAT` e `FERRO` em `vistas.py`. `cimento` e `bordeus` ficam muito escuros à sombra: para cinza claro usa `sujo`, para vermelho `rosa`.

Trabalha uma zona de cada vez e junta várias alterações antes de gerar.

**Feito:** todas as ruas principais e travessas de Vila Maior, quase toda Sandim com casas, Gião, Avenida Eleito Local, Santa Rita, Toqueira, Emigrantes, Fagilde, Praino e São João; em Canedo, a Rua Principal junto ao posto da GNR, a Rua do Centro Social em frente à escola, parte da Avenida do Mosteiro e da Rua da Igreja. **Por ver, sem pressa:** o resto de Canedo.

**Praino e São João:** Rua e Travessa do Praino, Rua e Travessa de São João. As vistas são de outubro de 2020 e, na Travessa do Praino a norte do largo, no início da Rua de São João e na Travessa de São João, de setembro de 2010. Estimado: alturas dos muros, tons, a cor da casa da Travessa do Praino que foi refeita depois de 2010, o que não se vê da rua e a planta da casa grande em U na Rua de São João, tirada da ortofoto. As redes de arame estão feitas como grade. Falta o espigueiro no fundo da Rua de São João, junto à Travessa do Barroco. Casas e muros que não se viam da rua ficaram com o aspeto sorteado.

## Faixas coladas ao quadrado
Sítios logo a seguir ao limite entram com a lista `"faixas"` em `mapas/vila_maior.json`: retângulos `[x0, z0, x1, z1]` em metros do mapa, múltiplos de 256, encostados ao quadrado ou a outra faixa. O quadrado, o centro e o aspeto das casas não mudam. `tools/faixas.py` explica o resto.
- Há uma só malha de alturas, um retângulo que apanha tudo, por isso não existe emenda. Só há blocos no quadrado e nas faixas; os de poente e norte têm números negativos.
- Nas faixas não há medidas da fotografia: larguras, árvores e chão são estimados. As casas e os muros vistos vão em `dados/medidas/vistas_<zona>.json`, um ficheiro por zona.
- No jogo, para saber se um ponto está no mapa usa `mundo.no_mapa()`, nunca `tam / 2`.
- Teste: `emendas`, com os percursos na constante `EMENDAS` de `teste.gd`.
- Gaêta (`gaeta.py`): o terreno logo por dentro dos muros altos do castelo está à altura da rua e a laje do pátio tapa-o. A ponte é um tabuleiro normal, só vestido de pedra; `sem_pilares` tira-lhe o pilar e as guardas abrem nas pontas, para o carro entrar a sair da curva.
- Travessa do Larvão (`larvao.py`): casa 74, casa térrea ao lado, anexos, muros e a largura da rua. O modelo do terreno punha a casa três metros acima da rua, porque apanhava os pinheiros: `relevo` corrige. Um módulo de sítio pode ter `mato(m)`, zonas com erva alta por cima do que a fotografia aérea mostrava. No material `detalhe` o brilho 0,3 é folhagem de sebe: não o uses noutras peças. Teste: `larvao`.
- Rua do Larvão (`rua_larvao.py` e `vistas_larvao.json`): refeita a partir do vídeo, contada em metros `s` desde o cruzamento com a Travessa. As fotografias dos vídeos mostram casas e matrículas de pessoas: servem só para olhar e **nunca entram no repositório**. A oficina do Larvão entra pelo lado esquerdo, a uns 305 m: não ponhas lá muros.
- Postes (`postes.py`): nas ruas de casas com menos de 8,6 m a luz vem num poste de betão, com cabos até ao seguinte; as mais largas ficam com o candeeiro de aço. `postes_a_mao` numa rua tira os sorteados. No mapa são `candeeiro` com `b = 1` e `madeira`.
- Muros nos ficheiros `vistas`: `acab` pode ser `blocos` (cimento à vista) ou `velho` (manchado); `topo` aceita `rede`, com `postes: betao`. É a transparência da cor que diz ao desenho qual é (`edificio.gdshader` e `grade.gdshader`).
- `marca = True` numa rua pequena pinta-lhe o eixo e as bermas, com tinta gasta. Remendo escuro no alcatrão: `strip` com cor abaixo de 0,5.
- Porto Carvoeiro (`porto_carvoeiro.py`): o cais é uma laje por cima do terreno, porque a malha de 2 m não faz uma parede a pique; o terreno só está alto a mais de `BORDO` metros da água. `sem_agua` tira o cais ao contorno do rio, `mata` junta árvores às encostas e `m.RIO` diz ao jogo onde está o Douro (`Mundo.no_rio`). As casas estão em `vistas_porto.json`.
- Guisande (`guisande.py`): é a primeira faixa a sul. O campo é plano à altura `m.GF_Y`, e `relevo` nivela a rua à volta, porque o modelo apanhava as copas das árvores. `SEM_MURO` tira o muro da fonte, já feito à mão. O percurso de terra em `EMENDAS` leva `true` no fim e segue os pontos em vez do GPS.

## Cuidados
- Faixas coladas ao mapa (`faixas.py`, lista `"faixas"` no JSON do mapa, `[x0, z0, x1, z1]` em múltiplos de 256 m): o quadrado e as faixas partilham a mesma grelha, por isso não há emenda. Fora do quadrado não há medidas da fotografia: larguras, telhados e árvores são estimados. As casas de cada faixa vão num `vistas_*.json` próprio; aí aceita-se também `telha` (cor do telhado). O relevo tem de continuar preso ao canto do quadrado (`sample_dem`), senão as alturas do mapa inteiro mudam. Juntar uma faixa muda um pouco a altura das ruas que acabam nesse lado do limite.
- Ligação Cavadinhas–Mosteiro (`vistas_sandim.json`): as ruas que saem dela ficam só nos primeiros metros, com barreira (tabela `ATE` em `cortes.py`). Teste: `ligacao`, e `ligacao 0 20` ou `ligacao 1 70` para a percorrer (sentido e km/h).
- Cortes das estradas (`cortes.py`, `"cortes": true` no JSON do mapa): os troços da lista `FORA` e tudo o que passa do limite saem depois de resolvidas as alturas da rede inteira (as ruas que ficam não mudam de altura) e não chegam a `estradas.json` (GPS, trânsito, corridas e missões). Os de `FECHADAS` têm piso mas não estão nesse ficheiro. Se a fonte das estradas mudar, os identificadores podem deixar de existir e a geração para com um erro. Teste: `python tools/confere_cortes.py jogo/mapas/vila_maior`.
- Canedo (`canedo_sitios.py`): cada sítio tem uma planta em `CASAS` e um lote em `LOTES`, que tira os muros e as árvores sorteados. O `relevo` põe o edifício num patamar e faz uma rampa direita até à berma. A capela da Piedade é chamada por `referencias.py`, a de Santa Luzia está em `moradas.py` e a escola em `escolas_canedo.py`. Um carro parado com `gnr=1` recebe as cores da GNR (`Perseguicao.pintar_gnr`), as mesmas das patrulhas.
- Guardas e placas das autoestradas (`guardas.py`): cada ponto é medido contra todo o alcatrão, por isso as guardas abrem sozinhas nas entradas e saídas. As placas das saídas estão na tabela `SAIDAS`. São desenhadas em `mundo.gd` (`portico` e `painel`).
- Casa 37 do Marzido: a rampa e o pátio são o próprio terreno, numa malha de 2 m. Antes de mexeres no `relevo`, corre `locais marzido`: desce, dá a volta e sobe com o carro mais baixo.
- Cruzeiro do Largo do Padrão (`_cruzeiro`, em `centro.py`): está ao centro da zona pintada de `ilhas.py` e tem 65 % do tamanho medido (3,1 m de altura em vez de 4,75), porque o dono do projeto o quis mais pequeno. `CRUZ` é o sítio e `CRUZ_E` a escala. `contorna_cruzeiro` desvia dele o GPS e o trânsito.
- Lombas da Rua de São Tiago (`LOMBAS`, em `lobao_centro.py`): junto ao 2010 e ao 1764, medidas na ortofoto. Para juntar outra na mesma rua basta mais um par de pontos, de berma a berma. São o próprio terreno, com 2 m de topo: mais estreitas, a malha de 2 m deixava-as aos altos e baixos. Têm 15 cm de altura no gerador (12 a 15 no jogo) e pedra de 1,2 m, mais do que as reais, porque o dono do projeto as quis mais sentidas: cerca de 0,3 g a 50 km/h. As marcas brancas param na pedra (`r.lombas`, lido por `strip` em `build_map.py`). Teste: `lombas`.
- Por cima do terreno, `jogo/codigo/lombas.gd` soma 8 cm de pedra abaulada com 1,5 m, sem a média que o carro e a moto fazem ao terreno: é o que dá a pancada. Só com o terreno passava por uma subida suave, por mais alto que fosse. Uma lomba nova em `LOMBAS` precisa também de entrar em `Lombas.LISTA`. `efeitos.gd` abana a imagem uma vez por eixo. Não obriga a gerar o mapa.
- Autoestradas (`autoestradas.py`): o perfil é refeito como uma curva suave e o terreno fica exatamente a essa altura debaixo do alcatrão. Qualquer obra no terreno junto a uma autoestrada tem de correr antes de `autoestradas.relevo`. As ruas vizinhas não mudam, a não ser as que se ligam a um acesso. `r.t` não é a distância real nas curvas (é medido antes de as arredondar): para inclinações usa a distância entre pontos. Testes: `autoestradas 0 4` a `autoestradas 3 4` (piso medido) e `autoestrada_a_fundo` (conduz a 120 km/h).
- Estádio de Lobão (`estadio_lobao.py`): o relvado é plano e a rua à volta sobe 8 m. O terreno de dentro só desce em `exteriores`, já com passeios feitos; as quadrículas que tocam no alcatrão não mudam, por isso cada muro ou degrau junto à rua mede o terreno e fica por cima dele. Os painéis são inventados: não ponhas marcas nem telefones reais.
- Estádio das Valadas, em Canedo (`estadio_canedo.py`): dois referenciais, `P` para o campo principal e `Q` para o de treinos. `relevo` aplana os dois campos e deixa os passeios à altura da rua; `_assenta` faz o degrau certo junto aos muros, já em `exteriores`. A bancada está encaixada na encosta e o patamar de cima fica à altura da Rua Dona Amélia. O portão está aberto e entra-se de carro até ao relvado: o teste `canedo estadio` faz esse percurso nos dois sentidos. A casa da entrada do campo de treinos foi recuada quase 5 m, porque na fonte estava em cima do alcatrão.
- Não mudes de sítio a ponta de uma rua sem mover as que lá se ligam: o GPS perde a ligação. Teste: `sitios 1`.
- Identificadores de ruas novas começam por carateres hexadecimais.
- Edifícios novos entram no fim da lista `bld`: o aspeto de cada casa depende do índice.
- `m.RALL.buffer(...)` no mapa inteiro demora segundos: usa `ruas.alarga(m, d)`. Regras que comparam cada árvore com todas as ruas precisam de um `STRtree`.
- O plano das janelas existe em dois sítios que têm de mudar juntos: `casa.gdshader` (`vao`) e `ruas.py` (`tipo_vao`).
- `detalhe.gdshader`: alfa 0,3 é folhagem; metal claro usa 0,4.
- Pátios e relvados são uma imagem lida pelo shader do terreno, não malhas: com malhas o jogo ficava 6 a 8 % mais pesado.
- O trânsito só anda em ruas com largura de 4,8 m ou mais; estacionar precisa de 5,9 m.
- Os trilhos a pé (`path`) não entram no mapa. Uma ponte que só se ligue a eles fica sem rua dos dois lados: `build_map.py` faz-lhe uma entrada de cerca de 5 m até ao terreno. Só há uma, em (301, -1912). Teste: `tabuleiros`.
- As ilhas ficam fora das faixas, porque os carros do trânsito não chocam com lancis. Teste `ilhas`.
- Semáforos só onde os dados abertos os têm: três sítios, 8 postes. A duração das fases é inventada.
- A Avenida Eleito Local ficou 5 a 13 % mais pesada em triângulos: não lhe juntes muito mais.
- Se as ruas mudarem corre `policia lista` (radares) e `locais lista` (oficinas, stands e bombas): dizem se algum lugar ficou tapado.
- Mesas, cadeiras, portas e degraus numa rua inclinada assentam no chão que têm por baixo, um a um (`_chao` em `lobao_centro.py`, que já conta com os 13 cm do passeio), e nunca na altura da fachada: era por isso que as mesas dos cafés de Lobão estavam no ar.
- A cor das placas com letras (`_placa`) não é convertida como a das outras peças. Para ficar igual ao toldo ou à lona onde assenta usa `_tinta`.
- Casas de particulares: no código e no jogo só a morada, nunca nomes.
- Sombras: cada objeto que faz sombra é desenhado até mais quatro vezes. Material novo rente ao chão entra em `CHAO` ou `RENTE` (`mundo.gd`), que não fazem sombra. A sombra das árvores conta com a ordem dos triângulos de `build_vegetation.py`. Para ver o que pesa: `--teste=desenho` (com ecrã).
- Rua de Caracas (`oficina_caracas.py`): a rua acaba onde começa o largo da oficina, para o lugar do carro ficar fora dela. A garagem tem o vão aberto a sério, com paredes por dentro.
- Rua da Ribeirinha (`ribeirinha.py`): a rua desce de 35 m até à marginal, pouco acima da água da Inha (11,9 m), e vai rente ao rio até ao cais. O eixo da marginal segue a margem (`_eixo`) e as alturas estão em `perfil`, que corre depois das autoestradas. `mais_agua` alarga e arredonda o contorno da Inha e abre a baía por baixo do cais; `agua.py` chama-a. O cais é uma laje com colisão, com o lugar da mota livre em `MOTA`. Depois de mexer, corre `ribeirinha`, `ribeirinha moto` e `emendas 7 0 25`.
- Rios onde se cai (`rios` em `mapa.json`, lido por `no_rio` em `mundo.gd`): o Douro e a Inha. Quem lá cai volta à estrada.
- Oficina de Lobão (`oficina_lobao.py`): a linha direita da rua ao lugar do carro tem de passar pelo meio da entrada do pátio, senão o condutor de teste bate no muro (`sitios 26`).

## Verde à volta do mapa (`volta.py`)
Desenho de 24 x 24 km por baixo de `mapa_grande.png`, com as mesmas contas de relevo, luz e cor: se mudares as cores de um, muda as do outro. A borda de `mapa_grande.png` fica transparente aos poucos. O Douro abaixo da barragem não vem nos contornos do OpenStreetMap: tira-se do relevo, que ali está ao nível do mar. A textura vai em BPTC, porque em S3TC as margens do rio ficavam aos quadrados.

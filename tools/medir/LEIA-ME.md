# Medir as paragens num PC a sério
Abre o último jogo gravado, fica parado e desliga uma coisa de cada vez (mostradores, trânsito, FSR, sombras), 40 s cada. Escreve `medicao.txt` com o tempo de cada imagem e o que mudou em cada paragem.
Usa uma pasta de gravações à parte, para não tocar nas verdadeiras.

1. Copia `VilaMaior.exe` e `VilaMaior.pck` para uma pasta nova e põe lá `override.cfg`.
2. Cria `%APPDATA%\medicao-vila-maior`, copia para lá os `.json`, `.cfg` e `.txt` da pasta do jogo e põe lá `medir.gd`.
3. Abre o exe da cópia. Fecha-se sozinho ao fim de uns 6 minutos.

O `override.cfg` nunca vai no ZIP do jogo.

Para medir primeiras aberturas põe também um ficheiro vazio `primeira.txt` na pasta de gravações, e usa uma pasta nova de cada vez, sem `shader_cache`. Mede o carro gravado, o S2000 aberto e a KTM.

# Lanternas traseiras personalizadas

Cada GLB em `assets/modelos/personalizacao/lanternas/` contém o par completo e usa a origem do respectivo carro. Para montar uma variante, substitua o nó original `lanternas` pelo conjunto, sob a raiz visual e com transformação identidade. Faça a substituição antes de o CarroVisual preparar o material de freio. Deve existir um único MeshInstance3D chamado `lanternas` na hierarquia do modelo montado.

A malha `lanternas` reúne as lentes vermelhas dos dois lados em um material. O sistema existente do jogo aumenta sua emissão ao frear. A malha `acabamento` reúne os detalhes fixos, incluindo os segmentos âmbar e cristal.

Para regenerar os modelos na raiz do projeto:

```sh
blender -b --python-exit-code 1 -P ferramentas/blender/gerar_lanternas.py
```

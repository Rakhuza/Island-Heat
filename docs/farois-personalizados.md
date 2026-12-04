# Faróis dianteiros personalizados

Cada GLB em `assets/modelos/personalizacao/farois/` contém as lentes esquerda e direita de uma opção. As medidas correspondem a cada modelo (o prefixo do arquivo diz qual). Os materiais representam as lentes e seus refletores. O jogo controla a projeção de luz pelos SpotLight3D existentes.
Cada GLB em `assets/modelos/personalizacao/farois/` contém as lentes esquerda e direita de uma opção. As medidas correspondem a cada modelo (o prefixo do arquivo diz qual). A Vetra Seriema tem a frente do Sabiá e usa os faróis dele. Os materiais representam as lentes e seus refletores. O jogo controla a projeção de luz pelos SpotLight3D existentes.

**Vetra Sabiá, Vetra Carcará e Montana Tropeiro.** Instancie o conjunto como filho da raiz do modelo visual, com transformação identidade. As novas máscaras cobrem os faróis originais. Para trocar de estilo, use um conjunto por vez.

**Vetra Sabiá, Montana Tropeiro e Montana Boiadeiro.** Instancie o conjunto como filho da raiz do modelo visual, com transformação identidade. As novas máscaras cobrem os faróis originais. Para trocar de estilo, use um conjunto por vez.

**Vetra Sabiá, Montana Tropeiro e Montana Capataz.** Instancie o conjunto como filho da raiz do modelo visual, com transformação identidade. As novas máscaras cobrem os faróis originais. Para trocar de estilo, use um conjunto por vez.

**Kaizen Hayate e Castellani Bastione.** As duas ópticas usam as tampas de fábrica (o Bastione tem tampas do mesmo tamanho e na mesma inclinação de capô que as do Hayate, então o `gerar_farois.py` gera as suas peças com `movel=True`). Com os faróis fechados, instancie o GLB na origem do modelo. Mova o nó `lente_e` para dentro de `escamoteavel_e` e `lente_d` para dentro de `escamoteavel_d`. Após o reparentamento, use transformação local identidade nas duas lentes. Assim cada óptica acompanha a rotação de sua dobradiça, inclusive durante o movimento de abertura.
**Kaizen Hayate e Castellani Rocca.** As duas ópticas usam as tampas de fábrica (o Rocca tem tampas do mesmo tamanho e na mesma inclinação de capô que as do Hayate, então o `gerar_farois.py` gera as suas peças com `movel=True`). Com os faróis fechados, instancie o GLB na origem do modelo. Mova o nó `lente_e` para dentro de `escamoteavel_e` e `lente_d` para dentro de `escamoteavel_d`. Após o reparentamento, use transformação local identidade nas duas lentes. Assim cada óptica acompanha a rotação de sua dobradiça, inclusive durante o movimento de abertura.
**Kaizen Hayate e Brava Onça.** As duas ópticas usam as tampas de fábrica (o Onça tem tampas do mesmo tamanho e na mesma inclinação de capô que as do Hayate, então o `gerar_farois.py` gera as suas peças com `movel=True`). Com os faróis fechados, instancie o GLB na origem do modelo. Mova o nó `lente_e` para dentro de `escamoteavel_e` e `lente_d` para dentro de `escamoteavel_d`. Após o reparentamento, use transformação local identidade nas duas lentes. Assim cada óptica acompanha a rotação de sua dobradiça, inclusive durante o movimento de abertura.

Para recriar os arquivos na raiz do projeto:

```sh
blender -b --python-exit-code 1 -P ferramentas/blender/gerar_farois.py
```

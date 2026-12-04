# Aros do Island Heat

Cada GLB em `assets/modelos/personalizacao/aros/` contém uma face de roda com a origem no centro e o exterior apontado para +X. A peça acompanha a roda como nó filho. A escala é (1, 1, 1). O pneu e a colisão continuam no carro.

No modelo visual, instancie o mesmo GLB em roda_dd, roda_td, roda_de e roda_te. Use os valores locais abaixo. Nos dois nós esquerdos, gire a peça 180° em Y na Godot.

| Modelo | X direito (m) | X esquerdo (m) |
|---|---:|---:|
| Vetra Sabiá | 0,08025 | −0,08025 |
| Montana Tropeiro | 0,09450 | −0,09450 |
| Kaizen Hayate | 0,077875 | −0,077875 |
| Vetra Carcará | 0,08025 | −0,08025 |
| Vetra Seriema | 0,08025 | −0,08025 |
| Montana Boiadeiro | 0,09450 | −0,09450 |
| Montana Capataz | 0,09450 | −0,09450 |
| Kaizen Arashi | 0,077875 | −0,077875 |
| Kaizen Kumo | 0,08025 | −0,08025 |
| Lucienne Brise | 0,08025 | −0,08025 |
| Lucienne Velours | 0,08025 | −0,08025 |
| Lucienne Escapade | 0,08025 | −0,08025 |
| Steiner Granit | 0,08025 | −0,08025 |
| Steiner Marmor | 0,08025 | −0,08025 |
| Steiner Basalt | 0,08025 | −0,08025 |
| Halvorsen Rattler | 0,0945 | −0,0945 |
| Halvorsen Kingsnake | 0,08025 | −0,08025 |
| Halvorsen Sidewinder | 0,0945 | −0,0945 |
| Castellani Torre | 0,08025 | −0,08025 |
| Castellani Bastione | 0,0945 | −0,0945 |
| Castellani Rocca | 0,0945 | −0,0945 |
| Brava Jaguatirica | 0,08025 | −0,08025 |
| Brava Onça | 0,08025 | −0,08025 |
| Brava Maracajá | 0,0945 | −0,0945 |

Y e Z são zero. Os deslocamentos posicionam o fundo de cada aro à frente da face texturizada original. Para editar os quatro desenhos e gerar os GLBs novamente, execute na raiz do projeto:

```sh
blender -b --python-exit-code 1 -P ferramentas/blender/gerar_aros.py
```

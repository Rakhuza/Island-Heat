extends Node
## Barramento de sinais globais (autoload "Eventos").
## Só para o que atravessa o jogo inteiro. Sinais entre partes de um mesmo
## sistema continuam locais, ligados por quem monta a cena.

## Mensagem curta para o jogador (o HUD mostra por alguns segundos).
signal aviso(texto: String)
## Uma corrida começou.
signal corrida_iniciada(evento: EventoCorrida)
## Uma corrida terminou. Chaves: evento, rota, preparacao, tempo.
signal corrida_terminada(resultado: Dictionary)
## A hora do jogo mudou (a cada minuto do jogo).
signal hora_mudou(hora: float)

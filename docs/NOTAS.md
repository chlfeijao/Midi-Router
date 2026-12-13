# MIDI Router — notas de projeto (Rev. 1.0 a 2.0)

Este repositório termina na Rev. 2.0. A Rev. 3, integrada ao Gravador ASIO, continua em outro repositório.

## Arquitetura
- Um único arquivo HTML, sem dependências nem compilação. Usa a Web MIDI API do Chrome/Edge (`requestMIDIAccess({sysex:true})`, com recuo para sem SysEx).
- Rotas guardadas no `localStorage` (`midirouter.v2`; migra `midirouter.v1`). Perfis em `midirouter.prof.v1`, opções do player em `midirouter.opts.v1`. A chave de uma rota é `entrada␟saída`, pelo nome da porta (portas de mesmo nome recebem `#2`, `#3`).
- Fontes internas: **Player MIDI** e **Envio SysEx** aparecem no MIDI IN e passam pelo mesmo roteamento dos controladores (canal, transposição e bloqueios valem para elas).
- Só uma janela roteia por vez (`BroadcastChannel`); as outras ficam em pausa para não duplicar mensagens.

## Envio e velocidade
- O perfil pertence à **saída**. Cada saída tem uma fila: `próxima = início + bytes × 0,32 ms × (100 / velocidade%) + pausa`. 0,32 ms é o tempo de 1 byte a 31.250 bps (10 bits).
- Enquanto uma saída recebe SysEx, tudo o que vai para ela entra atrás, na ordem.
- O Player espera o destino terminar o SysEx antes de seguir. Isso é necessário para atualizações de firmware em .mid (ex.: `mq_2_23.mid` do microQ).
- **Limite:** o Chrome não aceita uma mensagem SysEx dividida em pedaços. Por isso não dá para imitar o "buffer + delay" do MIDI-OX dentro de uma mensagem longa; o espaçamento é só entre mensagens.
- Agendamento com 150 ms de antecipação (`send(dados, timestamp)`) e relógio num Web Worker, para não engasgar com a aba em segundo plano.
- Ao parar, pausar ou pular, as notas já agendadas são soltas depois da janela de antecipação (Note Off + Sustain Off). O PÂNICO repete All Notes Off depois dessa janela.

## Perfis (valores iniciais)
| Perfil | Pausa | Velocidade | Origem |
|---|---|---|---|
| Genérico | 0 ms | 100% | — |
| Roland D-50 / D-550 | 40 ms | 100% | Roland: ≥ 20 ms entre pacotes sem handshake (+ margem) |
| Roland JV / XP | 30 ms | 100% | Manuais JV/XV: pacotes a cerca de 20 ms |
| Waldorf microQ | 60 ms | 100% | conservador, sem dado do fabricante |
| Kawai K3 / K3M | 120 ms | 50% | conservador, sem dado do fabricante |
| Yamaha AN1x | 100 ms | 100% | conservador, sem dado do fabricante |
| Alesis Ion | 100 ms | 100% | conservador, sem dado do fabricante |

O perfil é sugerido pelo nome da porta quando ele contém o modelo. Detecção pelo cabeçalho do SysEx: Roland `41` + modelo `14` (D-50), `46` (JV-80/880/90/1000), `6A` (JV-1080/2080/1010/XP); Waldorf `3E 10` (Q/microQ); Kawai `40`; Yamaha `43`; Alesis `00 00 0E`.

## Leitura de arquivos
- .mid formatos 0 e 1 (o 2 é lido como 1), .rmi (RIFF), status corrente, SysEx em vários pacotes (`F0` + continuações `F7`), mapa de andamento, divisão SMPTE.
- .syx: mensagens `F0…F7`; trechos quebrados são descartados.

## Testes (`tests/`)
Chrome sem interface (Playwright para Python) com portas MIDI simuladas.
```
pip install playwright
python tests/make_fixtures.py    # recria song.mid e bank.syx
python tests/run.py              # SysEx espaçado, player, SysEx antes de tocar, entrada ao vivo
python tests/run2.py             # notas soltas ao parar/pular, pânico, tela estreita
```
Resultado esperado em `run.py`: intervalos de 111,6 ms entre os pacotes JV (81,6 ms de transmissão de 255 bytes + 30 ms de pausa) e `errors []`.

## Pendências
- Nada foi testado com hardware real.
- Medir no hardware a menor pausa segura para microQ, K3, AN1x e Ion, e ajustar os padrões.

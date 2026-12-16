# ARA 842 — VTuber Studio

![Demonstração do VTuber Studio](assets/demo.gif)

<img src="assets/logo.svg" width="96" align="left" alt="Logo do ARA 842">

**Seu avatar, seu cenário, sua live — sem câmera e sem nuvem.**

O VTuber Studio monta a transmissão inteira na sua máquina: um avatar SVG
desenhado por parâmetros (cabelo, cores, tom de pele, roupa, acessório,
expressão, abertura da boca e inclinação da cabeça), cinco cenários
desenhados em SVG, overlays de chat e de alerta (seguidor, inscrição,
doação, raid), telas de "já vai começar" e "já volto" e um roteiro de live
com blocos, horários de relógio e checklist pré-live. Nada de captura de
rosto, conta ou telemetria: é desenho vetorial gerado localmente, pronto
para exportar como SVG e usar na sua ferramenta de transmissão favorita.

![Quarto de streamer do ARA 842](assets/print.png)

## O que ele faz

- **Avatar por parâmetros**: 4 cabelos (longo, curto, maria-chiquinha,
  moicano), 5 expressões (neutra, feliz, piscando, surpresa, triste),
  5 acessórios (orelhas de gato, fones com microfone, laço, óculos,
  nenhum), 5 tons de pele (incluindo fantasia), cores livres em hex,
  boca que abre de 0 a 1 e cabeça que inclina ±15°.
- **Cenários**: quarto neon, biblioteca, praia, espaço e café — cada um
  desenhado em SVG pelo próprio código, com paleta e elementos próprios.
- **Overlays**: painel de chat com as últimas mensagens, banner de alerta,
  tela de espera e tela de pausa, todos exportáveis como SVG 800×450.
- **Roteiro de live**: blocos com início/fim no relógio (vira a meia-noite
  sem quebrar), objetivo, overlay sugerido e movimento esperado do chat;
  segmentos próprios são aceitos se somarem a duração total. Checklist
  pré-live com 8 itens (microfone, avatar, overlays, moderação, água…).
- **Avisos úteis**: contraste WCAG do texto sobre o cenário, live longa
  demais sem pausa, boca fechada e chat vazio.

## Exemplo real (demo offline, saída conferida)

A demo monta a live da Luna Pixel desenhando emotes, às 20:00, por 90 min:

```text
$ ./bin/ara842 demo
ARA 842 · VTuber Studio — demo (2026-12-15)
Avatar Luna Pixel no cenário Quarto neon — “Desenhando emotes com o chat”
Live 20:00–21:30 (90 min, 5 blocos) · chat de exemplo: 4 mensagens · alerta: seguidor
  20:00–20:09  Abertura (9 min) — Tela de espera, boas-vindas e recados
  20:09–20:27  Conversa com o chat (18 min) — Ler mensagens e contar a semana
  20:27–21:07  Tema principal (40 min) — O conteúdo prometido no título da live
  21:07–21:21  Interação e desafios (14 min) — Enquete, desafios e leitura de alertas
  21:21–21:30  Encerramento (9 min) — Agradecer, raid para um colega e despedida
Cena SVG: 3601 bytes · sha256 b17625abf7b47f0b… · contraste texto/cenário 13.8:1
Checklist pré-live: 8 itens
```

![Gráfico do roteiro da demo](assets/grafico.svg)

## Como rodar

Requer apenas Python 3.10+ (biblioteca padrão, zero dependências):

```sh
./bin/ara842 demo                              # demonstração offline
./bin/ara842 planejar exemplo/live.json        # plano a partir do seu JSON
./bin/ara842 planejar exemplo/live.json --svg cena.svg   # exporta a cena
./bin/ara842 planejar exemplo/live.json --json # plano completo em JSON
./bin/ara842 grafico assets/grafico.svg        # gráfico do roteiro (SVG)
./bin/ara842 serve                             # quarto de streamer
./bin/ara842 --version
```

O `serve` abre o **quarto de streamer** em <http://127.0.0.1:8420>: monitor
sobre a mesa mostrando a cena ao vivo, ring light aceso, microfone no braço
articulado, teclado, caneca, pôsteres e prateleira — e a prancheta de
produção ao lado para trocar nome, tema, cenário, cabelo, expressão,
acessório, cores, boca e duração, simular o alerta e baixar a cena em SVG.

O JSON de entrada (veja `exemplo/live.json`) aceita `avatar`, `cenario`,
`tema`, `inicio` (HH:MM), `duracao_min`, `chat` (lista de
`{"usuario", "texto"}`), `alerta` (`{"tipo", "nome", "mensagem"}`) e
`segmentos` opcionais para um roteiro sob medida.

## API local

| Rota | O que devolve |
| --- | --- |
| `GET /` | o quarto de streamer (página) |
| `GET /api/health` | `{"ok": true, "agente": "ara842", "porta": 8420}` |
| `GET /api/demo` | plano completo da demo em JSON |
| `POST /api/planejar` | plano completo a partir do JSON enviado |

O plano inclui `cena_svg`, `avatar_svg`, os quatro `overlays`, o `roteiro`
com blocos e checklist, um `resumo` (horários, contraste, tamanho e hash da
cena) e `avisos`.

## Testes

```sh
make test    # 25 testes (unittest): avatar, cena, overlays, roteiro,
             # demo/gráfico determinísticos, CLI e servidor
make check   # testes + demo + planejar no exemplo + diff do gráfico
make assets  # regenera print.png e demo.gif (requer Pillow, só p/ assets)
```

## Privacidade

Tudo roda em `127.0.0.1:8420`, sem rede externa, sem CDN, sem telemetria e
sem câmera: o avatar é um desenho vetorial montado por parâmetros, não uma
captura do seu rosto. Os nomes de chat e alerta da demo são fictícios.
Lembrete de bom senso para a live de verdade: não mostre dados pessoais na
tela, revise as palavras bloqueadas da moderação e respeite as regras da
plataforma onde você transmite.

## Licença

MIT — Copyright (c) 2026 allyxzs. Veja [LICENSE](LICENSE).

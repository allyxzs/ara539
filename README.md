# ARA 539 — Analista Esportivo

![Demonstração do Analista Esportivo](assets/demo.gif)

<img src="assets/logo.svg" width="96" align="left" alt="Logo do ARA 539">

**A mesa do comentarista, com a súmula na mão.**

O Analista Esportivo transforma uma lista de resultados — do campeonato do
bairro, da pelada da firma, da liga que você acompanha anotando — em
classificação completa: pontos, desempates, forma recente, desempenho em
casa e fora, médias de gols e rating Elo. Tudo calculado na sua máquina,
a partir do CSV que você fornecer.

> **Sem placar ao vivo, sem integração externa.** Este agente não busca
> resultado nenhum na internet e não finge que busca: quem traz os placares
> é você, num arquivo CSV local ou colando na interface. A demo usa uma
> liga fictícia de 6 times.

![Mesa de comentarista do ARA 539](assets/print.png)

## O que ele calcula

- **Classificação** com desempate por pontos → vitórias → saldo de gols →
  gols pró → nome.
- **Aproveitamento (%)**, médias de gols pró/contra por jogo.
- **Forma recente** (últimos 5: V/E/D) e sequência atual (ex.: `3V`).
- **Casa × fora**: jogos, pontos e gols em cada condição.
- **Elo** partida a partida (K=20, vantagem de mando de +60, margem de
  gols pesando um pouco) — ótimo para comparar força além da tabela.
- **Confronto direto** entre dois times nos resultados fornecidos.
- Resumo da liga: gols, média por jogo, vitórias do mandante/visitante,
  melhor ataque e melhor defesa.

## Exemplos reais (demo offline, valores conferidos)

A demo embute uma liga fictícia de **6 times e 15 jogos** (32 gols,
2,13 por jogo; 7 vitórias do mandante, 5 empates, 3 do visitante):

| # | Time | P | V | E | D | GP | GC | SG | % | Forma | Elo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Estrelas do Norte | 13 | 4 | 1 | 0 | 8 | 2 | +6 | 86,7 | VVVVE | 1556 |
| 2 | Águias do Vale | 10 | 3 | 1 | 1 | 8 | 3 | +5 | 66,7 | VEVDV | 1526 |
| 3 | Bravos do Porto | 8 | 2 | 2 | 1 | 6 | 6 | 0 | 53,3 | DVEVE | 1511 |
| 4 | Dragões do Sul | 4 | 1 | 1 | 3 | 5 | 7 | −2 | 26,7 | EDDDV | 1473 |
| 5 | Farol Atlético | 3 | 0 | 3 | 2 | 4 | 8 | −4 | 20,0 | DEEED | 1472 |
| 6 | Cometas | 2 | 0 | 2 | 3 | 1 | 6 | −5 | 13,3 | EDDED | 1463 |

- Melhor ataque **e** melhor defesa: Estrelas do Norte (8 gols pró, 2 contra).
- Confronto direto Estrelas × Águias: 1 jogo, vitória das Estrelas por 1×0.

![Gráfico da súmula](assets/grafico.svg)

## Como rodar

Só Python 3.10+ da biblioteca padrão — nenhuma dependência.

```bash
./bin/ara539 demo                                   # liga fictícia, offline
./bin/ara539 tabela exemplo/resultados.csv          # sua tabela
./bin/ara539 confronto "Estrelas do Norte" "Águias do Vale"
./bin/ara539 grafico                                # gera assets/grafico.svg
./bin/ara539 serve                                  # mesa web local
./bin/ara539 --version
```

### Formato do CSV

```csv
rodada,mandante,visitante,gols_mandante,gols_visitante
1,Águias do Vale,Bravos do Porto,2,0
1,Cometas,Dragões do Sul,1,1
```

A coluna `rodada` é opcional. Linhas em branco e comentários com `#` são
ignorados. Um exemplo completo está em `exemplo/resultados.csv`.

## Interface web

`./bin/ara539 serve` sobe a mesa de comentarista em
**http://127.0.0.1:5390** (só localhost): monitor do estúdio, súmula de
papel pautado com a classificação e bolinhas de forma, e a pauta onde você
cola/edita o CSV e recalcula na hora. O selo "ESTÚDIO" avisa: nada ali é
ao vivo.

## API JSON (local)

| Rota | O que devolve |
|---|---|
| `GET /api/health` | `{"ok": true, "agente": "ara539", ...}` |
| `GET /api/demo` | CSV da demo + análise completa |
| `POST /api/analisar` | corpo `{"csv": "..."}` → resumo + tabela |

## Testes

```bash
make test    # unittest: núcleo, desempates, Elo, CLI e servidor
make check   # testes + gráfico byte a byte igual ao assets/grafico.svg
```

## Privacidade

Local e privado: nenhum dado sai da máquina, nenhuma requisição externa,
nenhuma dependência além da biblioteca padrão do Python. O servidor escuta
só em `127.0.0.1`.

## Licença

MIT — Copyright (c) 2026 allyxzs. Veja `LICENSE`.

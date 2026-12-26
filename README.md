# Crypto Signal Bot

Ein Programm, das den Kryptomarkt rund um die Uhr beobachtet und sich meldet, wenn eine Lage zu festgelegten Regeln passt. Es handelt mit Spielgeld.

_A program that watches the crypto market around the clock and sends a message when a situation matches fixed rules. It trades with play money._

## Deutsch

### Problem

Ein Kollege kennt sich mit Kursen aus, kann aber nicht den ganzen Tag vor dem Bildschirm sitzen. Fertige Handelsprogramme helfen ihm wenig: Sie zeigen nicht, nach welchen Regeln sie entscheiden, und selten, ob diese Regeln je funktioniert haben.

### Lösung

Der Bot rechnet 13 Kennzahlen aus, sucht nach 16 Kursmustern und fasst alles zu einer Punktzahl von −100 bis +100 zusammen. Zu jeder Punktzahl lässt sich nachlesen, woher sie kommt. Passt eine Lage, schickt er eine Nachricht über Telegram.

Eine KI liest zusätzlich Nachrichten und Wirtschaftszahlen. Sie darf einen Vorschlag kleiner machen oder stoppen. Selbst einen Kauf auslösen kann sie nicht, das lässt der Aufbau des Programms nicht zu.

### Wie es gebaut ist

- Die Regeln laufen als Strategie in [freqtrade](https://github.com/freqtrade/freqtrade), einem bekannten Open-Source-Projekt. Es kümmert sich um die Verbindung zur Börse, um Stop-Loss-Aufträge und um den Neustart nach einem Absturz.
- Beim Rechnen mit alten Kursen darf der Bot nichts wissen, was zu dem Zeitpunkt noch nicht bekannt war. Gekauft wird darum immer erst auf der nächsten Kerze.
- Ich habe die eigene Rechnung mit der von freqtrade verglichen: gleiche Strategie, gleiche Daten, 50 von 50 Käufen stimmen überein. Zwei Fehler, die dabei aufgefallen sind, stehen in [`docs/BACKTEST_METHODOLOGY.md`](docs/BACKTEST_METHODOLOGY.md).
- In Telegram gibt es zwei Rollen. Nur der Admin gibt etwas frei, Wünsche von anderen warten in einer Liste.
- Zum Projekt gehören 135 automatische Tests.

## English

### Problem

A friend knows his way around prices but cannot sit in front of a screen all day. Ready-made trading programs are little help. They do not show the rules they follow, and they rarely show whether those rules ever worked.

### Solution

The bot works out 13 indicators, looks for 16 chart patterns and combines everything into a score from −100 to +100. For every score you can read where it comes from. When a situation fits, it sends a message on Telegram.

An AI model also reads news and economic figures. It may shrink a suggestion or stop it. It cannot trigger a purchase, because the program is not built to allow that.

### How it is built

- The rules run as a strategy inside [freqtrade](https://github.com/freqtrade/freqtrade), a well-known open source project. It handles the exchange connection, stop-loss orders and restarts after a crash.
- When testing against old prices, the bot may not use anything that was unknown at that moment. It therefore always buys on the next candle.
- I compared my own calculation with the one in freqtrade: same strategy, same data, 50 out of 50 trades match. Two mistakes I found along the way are written up in [`docs/BACKTEST_METHODOLOGY.md`](docs/BACKTEST_METHODOLOGY.md).
- Telegram has two roles. Only the admin can approve something. Requests from others wait in a list.
- The project has 135 automated tests.

## Starten / Run it

```bash
cp .env.example .env
docker compose up -d
```

Mehr dazu in [`DOCKER.md`](DOCKER.md). / More in `DOCKER.md`.

Echte Aufträge sind ausgeschaltet (`LIVE_TRADING_ENABLED=false`). Das Projekt ist keine Anlageberatung und behauptet nicht, dass man damit Geld verdient. / Real orders are switched off. This project is not financial advice and does not claim to make money.

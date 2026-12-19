<p align="center"><img src="assets/icon.svg" alt="Easywave ESP Gateway" width="160"></p>

# Easywave ESP Gateway for Home Assistant

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=BaronT808&repository=ha-easywave-esp&category=integration)

**[English](#english) · [Deutsch](#deutsch)**

---

## English

A **teach-in assistant** for **Eldat Easywave** receivers (868.3 MHz) in Home Assistant. It uses an ESP32 with
a CC1101 radio module running the ESPHome component [esphome-easywave](https://github.com/BaronT808/esphome-easywave)
as radio – no Eldat USB stick needed.

> ⚠️ **Early version.** Tested in Home Assistant 2026.12 with an ESP32-C3 gateway and Eldat RCJ01 receivers
> (teach-in with button A, then on and off). Other Easywave receivers should work the same way but are untested.

### 1. About this project

I am not a programmer. The code and this repository were created by **Claude (Anthropic's AI assistant)**
in conversation with me. I test on my own devices and decide what goes in. I can report problems and test,
but I cannot review the code myself like a developer would.

This integration is **optional**. The ESPHome component works on its own with plain YAML (channels,
switches, covers). Use whichever you prefer – both are maintained.

### 2. What it can do

- **Teach receiver:** name, operating mode and area → press the program button on the receiver → the ESP
  sends the teach telegram → "Did the LED light up for about 4 seconds?" → the device appears with the
  matching entity. Each receiver gets its own random address – no limit on the number of receivers.
- **Operating modes** (same button use as Eldat's own integration):

  | Operating mode | Entity | Buttons sent |
  |---|---|---|
  | ON/OFF | switch | A = on, B = off |
  | UP/DOWN | cover | A = open, B = close |
  | UP/STOP/DOWN | cover with stop | A = open, B = close, C = stop |
  | IMPULSE | button | A |
  | UNIVERSAL | 4 buttons | A, B, C, D |
  | HEATING ON/OFF | switch | like ON/OFF, last command repeated every 4 hours |

- **Add transmitter:** press a button on a hand transmitter or wall switch → it appears as a device with
  an event entity (for automations) and buttons to press it from Home Assistant. Buttons are numbered from A, so
  pressing B also shows A (a one-button transmitter only gets A); further buttons appear after their first press.
- **Follow a hand transmitter (optional):** a switch or cover also changes its state when someone presses
  that hand transmitter.
- **Discovery:** an ESPHome device whose name starts with `easywave` shows up under "Discovered".

> ℹ️ Easywave is one-way: receivers do not report their state. Switches and covers show the last command.

### 3. What you need

- Home Assistant 2025.10 or newer
- An ESP with the ESPHome component **esphome-easywave 0.2.0 or newer**, added to Home Assistant via the ESPHome integration.
  With version 0.1.0, add the block from [esphome-actions-for-0.1.0.yaml](esphome-actions-for-0.1.0.yaml) under `api:` (not needed from 0.2.0 on – never both).

### 4. Installation step by step

1. HACS → three dots → **Custom repositories** → `https://github.com/BaronT808/ha-easywave-esp`, type **Integration** (or use the button above).
2. Download **Easywave ESP Gateway**, then restart Home Assistant.
3. Settings → Devices & services: your gateway appears under **Discovered** – or **Add integration** → "Easywave ESP Gateway" and pick the ESPHome device.

Manual installation: copy `custom_components/easywave_esp` to `/config/custom_components/` and restart.

### 5. Configuration

On the integration page:

- **Teach receiver:** follow the three steps. If the LED did not light up, choose "No – teach again".
- **Add transmitter:** start it, then press a button on the transmitter within 60 seconds.

Remove a device with its three-dot menu. The receiver keeps the address until you clear it on the receiver itself.

### 6. Using it in automations

- Transmitter pressed: trigger on the transmitter's **event entity** (event type `press_a` … `press_d`).
- Raw events from the ESP are still available as `esphome.easywave` (address, button).
- The integration only accepts button presses that its own gateway reports (Home Assistant adds the ESP's
  device id to each event). Events from other ESPHome devices or without this id are ignored. This is a
  plausibility check, not a proof: a Home Assistant administrator could still fire such an event by hand.

### 7. Back to plain ESPHome

Delete the integration (and remove it from HACS). The ESP and its own channels are not changed. Receivers
taught with this integration keep its addresses; you can use them in ESPHome YAML with `easywave.send`
(the address is shown as attribute `easywave_address` on every entity).

### 8. Troubleshooting

| Problem | Solution |
|---|---|
| "No Easywave gateway / action missing" | Update the ESPHome component to 0.2.0 or newer and install it on the ESP again (or add the actions block for 0.1.0). |
| Entities unavailable | The ESP is offline or not connected to Home Assistant. |
| "The gateway cannot send address …" | The receiver was taught with version 0.1.2 or older, whose random address the ESP cannot send. Delete the device and teach it again. |
| Receiver does not react | Teach again; check the receiver's operating mode; calibrate the frequency in ESPHome. |
| Transmitter not found | Known transmitters are skipped. Check "Easywave last received" on the ESP. |

### 9. Credits and license

- Radio and protocol: [esphome-easywave](https://github.com/BaronT808/esphome-easywave) (GPL-3.0), based on
  [easywave-tool](https://github.com/whitewhidow/easywave-tool) by **whitewhidow**.
- Operating modes and teach-in steps follow Eldat's own
  [Home Assistant integration](https://github.com/eldateas/HomeAssistant-Integration) (MIT). No code was copied.
- Easywave and Eldat are trademarks of ELDAT EaS GmbH. This project is not affiliated with Eldat.

Copyright (C) 2026 BaronT808. License: **GPL-3.0** ([LICENSE](LICENSE)). In plain words: you **may** use, change and share it. If you share a
changed version, you **must** publish it under GPL-3.0 with the source code. Closing the source is **not
possible**. There is **no warranty**.

---

## Deutsch

Ein **Anlern-Assistent** für **Eldat-Easywave**-Empfänger (868,3 MHz) in Home Assistant. Als Funkmodul dient ein
ESP32 mit CC1101-Modul und der ESPHome-Komponente [esphome-easywave](https://github.com/BaronT808/esphome-easywave) –
ohne Eldat-USB-Stick.

> ⚠️ **Frühe Version.** Getestet in Home Assistant 2026.12 mit einem ESP32-C3 als Gateway und Eldat-RCJ01-Empfängern
> (Anlernen mit Taste A, danach Ein und Aus). Andere Easywave-Empfänger sollten genauso funktionieren, sind aber ungetestet.

### 1. Über dieses Projekt

Ich bin kein Programmierer. Der Code und dieses Repository wurden von **Claude (dem KI-Assistenten von
Anthropic)** im Gespräch mit mir erstellt. Ich teste auf meinen eigenen Geräten und entscheide, was
hineinkommt. Ich kann Probleme melden und testen, aber den Code nicht selbst wie ein Entwickler prüfen.

Diese Integration ist **freiwillig**. Die ESPHome-Komponente funktioniert auch allein mit YAML (Kanäle,
Schalter, Rollläden). Nimm, was dir lieber ist – beides wird gepflegt.

### 2. Was es kann

- **Empfänger anlernen:** Name, Betriebsart und Bereich → Programmiertaste am Empfänger drücken → der ESP
  sendet das Anlern-Telegramm → „Hat die LED etwa 4 Sekunden geleuchtet?“ → das Gerät erscheint mit der
  passenden Entität. Jeder Empfänger bekommt eine eigene Zufallsadresse – ohne Begrenzung der Anzahl.
- **Betriebsarten** (Tastenbelegung wie bei Eldats eigener Integration):

  | Betriebsart | Entität | Gesendete Tasten |
  |---|---|---|
  | EIN/AUS | Schalter | A = Ein, B = Aus |
  | AUF/ZU | Rollladen | A = Auf, B = Zu |
  | AUF/STOPP/ZU | Rollladen mit Stopp | A = Auf, B = Zu, C = Stopp |
  | IMPULS | Taster | A |
  | UNIVERSAL | 4 Taster | A, B, C, D |
  | HEIZUNG EIN/AUS | Schalter | wie EIN/AUS, letzter Befehl alle 4 Stunden wiederholt |

- **Sender hinzufügen:** eine Taste am Handsender oder Wandtaster drücken → er erscheint als Gerät mit
  Ereignis-Entität (für Automationen) und Knöpfen, um ihn aus Home Assistant zu drücken. Die Tasten sind ab A
  durchnummeriert: Drückst du B, erscheint auch A (ein Sender mit nur einer Taste bekommt nur A); weitere Tasten kommen nach dem ersten Drücken dazu.
- **Handsender mitverfolgen (optional):** Schalter oder Rollladen ändern ihren Zustand auch, wenn jemand
  diesen Handsender drückt.
- **Erkennung:** Ein ESPHome-Gerät, dessen Name mit `easywave` beginnt, erscheint unter „Entdeckt“.

> ℹ️ Easywave funkt nur in eine Richtung: Empfänger melden ihren Zustand nicht zurück. Schalter und
> Rollläden zeigen den letzten Befehl.

### 3. Was du brauchst

- Home Assistant 2025.10 oder neuer
- Einen ESP mit der ESPHome-Komponente **esphome-easywave 0.2.0 oder neuer**, in Home Assistant über die ESPHome-Integration eingebunden.
  Bei Version 0.1.0 den Block aus [esphome-actions-for-0.1.0.yaml](esphome-actions-for-0.1.0.yaml) unter `api:` einfügen (ab 0.2.0 nicht nötig – nie beides).

### 4. Installation Schritt für Schritt

1. HACS → drei Punkte → **Benutzerdefinierte Repositories** → `https://github.com/BaronT808/ha-easywave-esp`, Typ **Integration** (oder den Knopf oben benutzen).
2. **Easywave ESP Gateway** herunterladen, dann Home Assistant neu starten.
3. Einstellungen → Geräte & Dienste: Dein Gateway erscheint unter **Entdeckt** – oder **Integration hinzufügen** → „Easywave ESP Gateway“ und das ESPHome-Gerät auswählen.

Von Hand: `custom_components/easywave_esp` nach `/config/custom_components/` kopieren und neu starten.

### 5. Konfiguration

Auf der Seite der Integration:

- **Empfänger anlernen:** den drei Schritten folgen. Hat die LED nicht geleuchtet, „Nein – noch einmal anlernen“ wählen.
- **Sender hinzufügen:** starten, dann innerhalb von 60 Sekunden eine Taste am Sender drücken.

Ein Gerät entfernst du über sein Drei-Punkte-Menü. Der Empfänger behält die Adresse, bis du sie am Empfänger selbst löschst.

### 6. In Automationen benutzen

- Sender gedrückt: Auslöser auf die **Ereignis-Entität** des Senders (Ereignistyp `press_a` … `press_d`).
- Die Roh-Ereignisse vom ESP gibt es weiterhin als `esphome.easywave` (address, button).
- Die Integration nimmt nur Tastendrücke an, die ihr eigenes Gateway meldet (Home Assistant hängt an jedes
  Ereignis die Geräte-ID des ESP an). Ereignisse anderer ESPHome-Geräte oder ohne diese ID werden ignoriert. Das ist
  eine Plausibilitätsprüfung, kein Beweis: Ein Home-Assistant-Administrator könnte so ein Ereignis trotzdem von Hand auslösen.

### 7. Zurück zu reinem ESPHome

Integration löschen (und in HACS entfernen). Der ESP und seine eigenen Kanäle bleiben unverändert. Mit dieser
Integration angelernte Empfänger behalten deren Adressen; du kannst sie in ESPHome-YAML mit `easywave.send`
weiter benutzen (die Adresse steht bei jeder Entität im Attribut `easywave_address`).

### 8. Fehlersuche

| Problem | Lösung |
|---|---|
| „Kein Gateway / Aktion fehlt“ | ESPHome-Komponente auf 0.2.0 oder neuer bringen und neu auf den ESP installieren (oder bei 0.1.0 den actions-Block einfügen). |
| Entitäten nicht verfügbar | Der ESP ist offline oder nicht mit Home Assistant verbunden. |
| „Das Gateway kann die Adresse … nicht senden“ | Der Empfänger wurde mit Version 0.1.2 oder älter angelernt; dessen Zufallsadresse kann der ESP nicht senden. Gerät löschen und neu anlernen. |
| Empfänger reagiert nicht | Neu anlernen; Betriebsart am Empfänger prüfen; Frequenz in ESPHome kalibrieren. |
| Sender wird nicht gefunden | Bekannte Sender werden übersprungen. Am ESP „Easywave letzter Empfang“ prüfen. |

### 9. Dank und Lizenz

- Funk und Protokoll: [esphome-easywave](https://github.com/BaronT808/esphome-easywave) (GPL-3.0), aufbauend auf
  [easywave-tool](https://github.com/whitewhidow/easywave-tool) von **whitewhidow**.
- Betriebsarten und Anlernschritte orientieren sich an Eldats eigener
  [Home-Assistant-Integration](https://github.com/eldateas/HomeAssistant-Integration) (MIT). Es wurde kein Code übernommen.
- Easywave und Eldat sind Marken der ELDAT EaS GmbH. Dieses Projekt hat nichts mit Eldat zu tun.

Copyright (C) 2026 BaronT808. Lizenz: **GPL-3.0** ([LICENSE](LICENSE)). In einfachen Worten: Du **darfst** es benutzen, ändern und weitergeben.
Gibst du eine geänderte Version weiter, **musst** du sie ebenfalls unter GPL-3.0 mit Quellcode veröffentlichen.
Den Quellcode zu verschließen ist **nicht möglich**. Es gibt **keine Garantie**.

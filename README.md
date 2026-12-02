# Fantini Cosmi CH193 – Home Assistant

Unofficial cloud integration for the Fantini Cosmi CH193 Wi-Fi thermostat using Intelliclima+. / Integrazione cloud non ufficiale per il cronotermostato CH193 Wi-Fi.

## Italiano

### Funzioni
- Temperatura ambiente e impostata, stato del relè.
- Modalità manuale (heat) e spegnimento (antigelo).
- Regolazione in gradi interi da 5 a 30 °C, in modalità manuale.
- Aggiornamento ogni 60 secondi.

### Installazione HACS (repository personalizzato)
1. Aprire HACS, menu ⋮, Repository personalizzati.
2. Aggiungere `https://github.com/Valelaco/ha-fantini-cosmi-ch193` con categoria Integrazione.
3. Scaricare Fantini Cosmi CH193 e riavviare Home Assistant.
4. Impostazioni → Dispositivi e servizi → Aggiungi integrazione → Fantini Cosmi CH193.
5. Inserire nome utente (non email) e password Intelliclima+.

Installazione manuale: copiare `custom_components/fantini_ch193` nella cartella `custom_components` di Home Assistant, riavviare e configurare come sopra.

## English

### Features
- Current and target temperature, relay state.
- Manual heating and off (frost protection).
- Integer temperature settings from 5 to 30 °C in manual mode.
- Cloud polling every 60 seconds.

### Installation
Add `https://github.com/Valelaco/ha-fantini-cosmi-ch193` as a custom Integration repository in HACS, download the integration and restart Home Assistant. Go to Settings → Devices & services → Add integration → Fantini Cosmi CH193. Enter your Intelliclima+ username (not email) and password.

For manual installation, copy `custom_components/fantini_ch193` into Home Assistant's `custom_components` directory and restart.

## Limits / Limitazioni

Only CH193 Wi-Fi has been tested, on Home Assistant Core 2026.11.2. Internet and the vendor cloud are required. Schedules and other operating modes are not supported. Relay state is not physical flame detection. Long-term reliability and HACS installation have not yet been independently verified. The integration uses `pyintelliclima==0.5.0` and undocumented cloud endpoints that may change. Never post credentials or tokens in issues.

Solo CH193 Wi-Fi collaudato. Richiede Internet e cloud del produttore; non supporta programmazione oraria o altre modalità. Lo stato del relè non conferma la presenza fisica della fiamma. Stabilità a lungo termine e installazione HACS ancora da verificare. Non pubblicare credenziali o token nelle segnalazioni.

Independent project, not affiliated with Fantini Cosmi. / Progetto indipendente, non affiliato a Fantini Cosmi.

License: MIT (see LICENSE in repository).

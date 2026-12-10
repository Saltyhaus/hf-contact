# <img src="assets/icon.png" width="44" alt="" align="top"> HF Contact

[![build](https://github.com/Saltyhaus/hf-contact/actions/workflows/build.yml/badge.svg)](https://github.com/Saltyhaus/hf-contact/actions/workflows/build.yml)
[![release](https://img.shields.io/github/v/release/Saltyhaus/hf-contact)](https://github.com/Saltyhaus/hf-contact/releases/latest)

Echo test and short messages to a [Mercury](https://github.com/Rhizomatica/mercury) station, over HF, through your own Mercury modem.

![HF Contact after an echo test, a message and a reply](docs/screenshot.png)

<img src="docs/screenshot-narrow.png" alt="HF Contact on a small screen, calling AG7JC" width="300" align="right">

The station you call sits on a radio-style screen: its call and dial frequency, whether it's on the air now, whether your Mercury connects to it, and a lamp for the call itself (CALLING, LINKED, ECHO, FAILED). On a small screen everything stacks into one column, like this.


You already run Mercury with your radio. HF Contact uses it to call a station and:

- **Echo test**: the station answers right away, in the same call, with how it heard you (SNR and speed as its modem measured them). It's a quick "can we hear each other?" check.
- **Send a message**: a short text (2000 characters), signed with your name and grid if you add them.
- **Check for replies**: anything the operator wrote back is waiting at the station. It's sent to you the next time you call.
- **Run an echo service** (new in 0.4.0): your own station answers other people's echo tests while you're away, so there's one more station to test against.

By default it calls **AG7JC**. Settings can point it at any station running mercury-connector with guest mode (see [The other end](#the-other-end)).

## What you need

- **Mercury** running on this computer, set up with your radio's audio and PTT. That's all HF Contact talks to: you **don't** need mercury-connector or anything else on your side. HF Contact doesn't start Mercury for you, so start it first. **Use a Mercury that connects to the station you're calling.** Mercury versions connect only within their group: **1.9.28** only to 1.9.28, **1.9.27** only to 1.9.27, **1.9.25 and 1.9.26** to each other, and **1.9.20 to 1.9.24** to each other (anything older connects to none of them). AG7JC runs **1.9.28**, so use 1.9.28: 1.9.27 and older don't connect to it. The app checks this for you before you call.
- **Nothing else using Mercury.** It serves one program at a time, and since 1.9.24 it turns the rest away. Close Winlink Express or Pat first, and stop mercury-connector (in [OffGrid Comms](https://github.com/Saltyhaus/offgrid-comms), press **Pause mail**: Mercury and the radio stay on). If Mercury turns HF Contact away, the app says which program has it (on Linux, for programs you started; on Windows it lists the usual ones).
- **Your radio on the station's frequency.** For AG7JC, that's **14.105 MHz USB (dial)**.

### With OffGrid Comms on the same computer

[OffGrid Comms](https://github.com/Saltyhaus/offgrid-comms) runs Mercury for you, and its mail connector keeps hold of it. To use HF Contact alongside it:

1. In OffGrid, set the HF switch to **MERCURY**. That starts Mercury (OFF stops Mercury too, and then HF Contact has nothing to call through).
2. Press **Pause mail**. The connector steps aside; Mercury and the radio stay on.
3. Use HF Contact.
4. Press **Resume mail** when you're done, or leave it: mail comes back on its own after 10 minutes with nothing using Mercury.

## Install

**Windows:** download **[HF-Contact.exe](https://github.com/Saltyhaus/hf-contact/releases/latest/download/HF-Contact.exe)** (latest release) and run it. No install, no Python needed.

> Windows may say *"Windows protected your PC"* the first time. The .exe isn't code-signed, which is normal for small open-source tools. Click **More info › Run anyway**. It's built from this repo's source by GitHub Actions; the build log is on the [Actions](https://github.com/Saltyhaus/hf-contact/actions) tab.

**Linux:** you need Python 3.9 or newer with Tk.
```
sudo apt install python3-tk          # Debian/Ubuntu, if Tk isn't there yet
git clone https://github.com/Saltyhaus/hf-contact.git && cd hf-contact
./hf-contact.py
```

To put it in your app menu with its icon: `./install.sh` (undo with `./install.sh --remove`).

## Use

1. Check the screen under **Calling** (a card with a light, in the other looks): **ON AIR** (green), **BUSY** (amber) or **OFF AIR** (red) shows whether the station is on the air right now, from the same live feed as its website. The feed only counts for the station it names, so calling someone else never shows AG7JC's light. With no internet, or for a station without a feed, it just says so, and you can still call.
   The **MERCURY** tag and the line under it compare your Mercury with the station's: green (✓) if they connect, amber (✗) if they don't. Mercury versions connect only within their group: **1.9.28** only to 1.9.28, **1.9.27** only to 1.9.27, **1.9.25 and 1.9.26** to each other, **1.9.20 to 1.9.24** to each other, and the groups don't connect to each other (since 1.9.25 the refusal is logged; before, the calls were simply never answered). AG7JC runs 1.9.28, so you need 1.9.28 to reach it. A version newer than the app knows shows as "not known yet": check Mercury's release notes. It asks the Mercury that's running on this computer, so start Mercury first. With no internet there's no comparison, and you can still call.
2. Enter your callsign. Grid and name are optional.
3. **Echo test**: it calls, sends a ping, shows the station's report on you, and hangs up.
4. **Send message**: same, with your text.
5. **Check for replies**: calls and collects anything waiting for you.

**Hang up** ends a call early. History keeps everything on this computer, and the **Modem log** shows what Mercury reported.

On a wide screen, History and the modem log sit beside the controls and use the window's full height; drag the handle between them to share the space. On a smaller screen the window fits the screen and scrolls instead of cutting off the bottom, and it remembers the size you leave it at. **Settings › Look** picks the look: **Console** (the default: a graphite case, dark glass screens and hardware buttons, the same look as [OffGrid Comms](https://github.com/Saltyhaus/offgrid-comms) and HBlinkX), AG7JC (charcoal, bone and amber), Dark, Night (all red, for night vision), Light or Classic (the original teal). If you used an earlier version, your saved look stays until you pick another. Console's readouts use [Share Tech Mono](https://fonts.google.com/specimen/Share+Tech+Mono) (SIL Open Font License), which comes with the app and is loaded for it only: nothing is installed on your computer. **Settings › Text size** (Small, Normal, Large). Both offer to restart the app to apply.

<img src="docs/version-mismatch.png" alt="Your Mercury differs from the station's" width="420">

If the station says it's off the air or busy, or your Mercury version doesn't match the station's, the app asks before calling: once. After that the screen keeps saying it, with no more pop-ups until something changes. For a station that doesn't publish its version, it shows yours and reminds you that both ends need the same one.

Once a day the app checks GitHub for a newer release and, if there is one, shows a line: **HF Contact x.y.z is out -- Update now**. **Settings › Check for updates** asks right away. Update now asks first, then:

- a **git clone** (the Linux install above) moves forward to the new version (if you've changed files in it, it leaves them alone and says so);
- an **unzipped download** gets the new program files, with the old ones kept in `hf_contact.old`;
- the **Windows .exe** is replaced by the new one, with the old one kept as `HF-Contact.exe.old`.

Your settings and history stay, and HF Contact starts again by itself. It won't update during a call or while the echo service is on. No internet, nothing shown.

Mercury's TNC port is 8300 unless you changed it. If you did, set it under **Settings**, along with the live status address (the station website's hf-contact.json) if you're calling a station other than AG7JC.

## Run an echo service

Tick **Run an echo service** and your Mercury answers calls to your callsign by itself. Anyone with HF Contact (or a mercury-connector station) can call you for an echo test and get back how you heard them, in the same format AG7JC sends.

![HF Contact running an echo service, after answering a caller](docs/echo-service.png)

- **Echo tests only.** Messages people send aren't kept. The caller gets one short note saying so, and History notes that a message came in (not what it said).
- **Limits**, so an unattended station can't be kept on the air: 3 echo replies per call, a call is hung up after 3 minutes or after 60 seconds of nothing, and each caller gets 6 calls an hour.
- **Your own calls come first.** Press Echo test or Send message and the service pauses, then goes back to listening when you're done.
- **Hours:** under **Settings**, all the time or between two hours (this computer's time). Outside them, Mercury is left alone. The switch is always off when the app starts.
- History lists every echo it answered, with the caller's signal, and a desktop notice pops up when someone tests against you (switch it off in Settings). The notice is silent on purpose: on a radio computer the default sound card may be the radio's.
- **Off means off.** Stopping the service, pausing it or quitting the app tells Mercury to stop answering calls. If the app crashes or the computer loses power while the service is on, Mercury's listening is switched off the next time HF Contact starts.

<img src="docs/echo-service-settings.png" alt="Echo service settings: hours and dial frequency" width="420">

### Where you may run it (US)

With the service on, your station transmits with nobody at the radio. In the US that's **automatic control** ([47 CFR 97.221](https://www.law.cornell.edu/cfr/text/47/97.221)): General class or higher, and only inside the automatic-control data segments, unless someone is monitoring.

| Band | Segment | Dial (USB) for Mercury's 2.3 kHz signal |
|---|---|---|
| 20 m | 14.0950–14.0995 and 14.1005–14.112 MHz | **14.101–14.109 MHz** |
| 40 m | 7.100–7.105 MHz | **7.100–7.102 MHz** |

There are segments on 80, 30, 17, 15, 12 and 10 m too. Mercury's signal sits about 0.35–2.65 kHz above the dial, so the whole of it has to fit inside a segment (14.100 itself is the beacon window, between the two 20 m segments).

Put your dial frequency in **Settings** and the app checks it. Or give it your rigctld address (e.g. `127.0.0.1:4532`) and it reads the dial from the radio every 30 seconds while the service is on, so the check follows the radio if someone retunes it. Outside a segment you get a warning, not a block: *you are running outside the automatic control segment in the US, must monitor or be in an area that allows.* Other countries have their own rules, and you may be sitting at the radio. HF Contact doesn't tune your radio; it only checks the number you give it.

## Station list

If the station you call publishes a list of stations (AG7JC's is `https://ag7jc.com/data/stations.json`), **Settings** offers them in a drop-down: pick one and its call, frequency, grid and listening hours fill in (in UTC and your own time). Each is marked **worked on air** (it has been reached over HF) or **listed** (added on request), and stations running an echo service say so. You can still type any callsign. The last list downloaded is kept, so the drop-down works in the field with no internet.

**List my station…** (in Settings) asks whoever runs the list to add your station, or take it off. It fills in your call, grid, frequency, hours (converted to UTC) and Mercury version; you tick that it's OK to show publicly. Send it **over Mercury** (one call to the list's owner) or by **Email** (or **Copy** it into any mail). It's a request: the owner checks it and adds it by hand.

```json
{"updated": "2026-11-03T18:00:00Z",
 "submit": {"call": "AG7JC", "email": "joshua@ag7jc.com"},
 "stations": [{"call": "AG7JC", "freq_mhz": 14.105, "grid": "DM12", "hours_utc": [1, 6],
               "echo_service": true, "worked": true, "last_confirmed": "2026-11-03",
               "status_url": "https://ag7jc.com/data/hf-contact.json"}]}
```

Only `call` is required. To give your own station a live light and version check in everyone's app, publish a status file like AG7JC's with your `"callsign"` in it and put its address in `status_url`.

## Log it

**Export ADIF…** above History saves your contacts for a logbook (QLog, Wavelog, Log4OM...): echo tests you ran, calls where a message or reply went through, and echo tests your service answered, with frequency, band, your grid and the signal reports. ADIF has no Mercury mode yet, so they're logged as mode `DYNAMIC` (its mode for adaptive ARQ modems like VARA) with "Mercury" in the comment. History from before 0.5.0 didn't record contacts and isn't exported.

## Good to know

- **Messages are plain text over amateur radio.** Anyone can read them. No business traffic, nothing encrypted.
- **Mercury 1.9.27 and later can encrypt their sessions** (`[crypto] mode` in mercury.ini, off unless you turn it on). Amateur traffic has to be readable, so HF Contact asks Mercury for clear sessions, and if a link comes up encrypted anyway (`mode = required`) it hangs up before sending anything and tells you why. The echo service does the same. Leave `mode = off`.
- **The station limits what it accepts** from callers it doesn't know: 4 KB per message, a few messages and echo pings per call.
- **The other station may be unattended.** AG7JC listens in an automatic-control segment (FCC §97.221), which is why it's on 14.105.

## The other end

The station runs [mercury-connector](https://github.com/Rhizomatica/mercury-connector) with **guest mode** (`-g`), currently on the `multi-peer` branch of [Saltyhaus/mercury-connector-fork](https://github.com/Saltyhaus/mercury-connector-fork). With `-g`:

- a message named `echo…` is answered in the same session
- other messages go to the operator's inbox, under the callsign that actually connected
- replies placed in `<outgoing>/<CALLSIGN>/` go out when that station calls
- the connector never calls guests itself

## How it talks to Mercury

It uses the same interface as the VARA-style TNC: a text control port (`MYCALL`, `CONNECT`, `DISCONNECT`, `ENCRYPT OFF`, plus status lines like `CONNECTED`, `ENCRYPTED LINK` / `UNENCRYPTED LINK`, `SN`, `BITRATE`, `BUFFER`), and the data port next to it. Mercury before 1.9.27 answers `ENCRYPT OFF` with `WRONG`, which does no harm. Messages use mercury-connector's framing:

```
4-byte little-endian length | filename "\n" | payload
```

`hf_contact/tnc.py` is that layer on its own, with no user interface code, if you want to reuse it.

## Development

```
python3 -m unittest tests.test_session tests.test_mercury_version tests.test_echo_service tests.test_extras tests.test_encryption tests.test_look
CONNECTOR=/path/to/mercury-connector python3 -m unittest tests.test_end_to_end
```

`test_encryption` runs the same fake modems with Mercury 1.9.27's encryption modes. `test_echo_service` has HF Contact call HF Contact: one fake modem runs the echo service, the other calls it the normal way. The end-to-end test runs a real mercury-connector (with `-g`) against the app, over `tests/fake_air.py`: two fake Mercury modems joined by a fake radio path.

The screenshots here come from the real window over that same fake radio path (on Linux, under `xvfb-run`):

```
SIZE=1280x800 CONNECTOR=/path/to/mercury-connector python3 tests/screens.py out/wide/   # two columns
CONNECTOR=/path/to/mercury-connector python3 tests/screens.py out/narrow/                # 560x860
python3 tests/screens_service.py out/service/                                           # the echo service
```

## License

GPL-3.0-or-later, same as Mercury and mercury-connector. Share Tech Mono (`assets/fonts`) is under the SIL Open Font License 1.1 (`assets/fonts/ShareTechMono-OFL.txt`). 73 de AG7JC.

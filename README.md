# SPAppstore apps

The repository that [Homebrew](https://github.com/aaayd/SPAppstore), the app installer for Volvo Sensus head units, starts with.
If it is not in your list: open **Homebrew**, then **Repositories**, **Add repository**, and type `aaayd/SPAppstore-Repo`.

| App | Version | IHU | By | Source |
|---|---|---|---|---|
| Android Auto+ | 3.1.0 | 3.2 only | aaayd | [Source](sources/AndroidAutoPlus-3.1.0.zip), also on [GitHub](https://github.com/aaayd/SensusAndroidAutoPlus) ([GPL 3.0](licenses/androidautoplus.txt)). Android Auto on the full screen, by cable or Wi-Fi, with the voice button on the steering wheel (hold it) and [music, turns and a map on the driver display](https://github.com/aaayd/SensusAndroidAutoPlus/blob/main/docs/DETAILS.md#the-driver-display), made after [OpenAuto Prodigy](https://github.com/mrmees/openauto-prodigy). **You need:** an IHU 3.2 that has the car's own Android Auto, with its auto-launch turned off; an Android phone with Android Auto set up; a USB data cable in the socket the car's own Android Auto uses. No certificate needed: the public one of aasdk is in it. Unofficial, not affiliated with Google |
| CarPlay Full | 0.8.1 | 3.0, 3.1, 3.2 | nis057489 | [Sensus_Fullscreen_Carplay](https://github.com/nis057489/Sensus_Fullscreen_Carplay) ([GPL 2.0](licenses/carplay-full.txt), cut down from [Lysview](https://github.com/Lystic317/lysviewv2.0) by Zephyre195, on [CarPlay Core](https://github.com/nis057489/Sensus-CarPlay-Core)). One tap to CarPlay in full view, and live in the tile on the home screen. For units with CarPlay enabled. **Runs in cars with a 3.0, a 3.1 and a 3.2, as owners told us.** On a 3.0 CarPlay is in full view only, with no tile. Uninstall Lysview first: only one of the two can run. Off until you turn it on: [the iPhone's map on the 12.3" driver display](https://github.com/nis057489/Sensus_Fullscreen_Carplay#the-map-on-the-driver-display-experiment), an experiment that may stutter, freeze or stop CarPlay. It needs **Show Map** in the car's own driver display settings. New in 0.8.1: the part that shows CarPlay is rewritten in a clearer structure, with no new feature; it ran well in an XC40 with a 3.2, and has not been tried on a 3.0 or 3.1 yet, so 0.6.18 stays in the list to go back to. New in 0.7: a long swipe that begins outside the picture does not move CarPlay. New in 0.6.18: the map also on cars with an IHU 3.2 whose CarPlay program is `0F5D5C05`, not tried in such a car yet. New in 0.6.17, by ppftt: the map on the driver display with more wireless adapters, such as the Carlinkit Mini Ultra 3. Not every adapter shows it. New in 0.6.16: two fingers are only for zooming, the slide is taken out; two likely causes of a crash are fixed; and on a 3.0 the map on the driver display, which works with a wired iPhone, as an owner told us. Not tried in a car yet: wireless adapters on a 3.0, and its CarPlay program `08B3C81F`. New in 0.6.11: pinch to zoom, tried in an XC40 with a 3.2. It is off until you turn it on: unplug the iPhone, choose **On** beside **Two fingers on CarPlay** in full view, and connect it again. Apple Maps needs iOS 26 for it. New since 0.5.1: the first start asks whether you want the map; the radio goes on when the app is opened, by mazzarin; the second iPhone, or the same one connected again, gets the full size too; and CarPlay comes back also if the iPhone came or went while the reversing camera was on, which is tested in an emulator only |
| Doom | 0.1.3 | 3.0, 3.2 | id Software / doomgeneric | [SensusDoom](https://github.com/aaayd/SensusDoom) ([GPL 2.0](licenses/doom.txt)), with the shareware WAD |
| Feature Scan | 0.1.0-beta | 3.2 only | nis057489 | [Source](sources/FeatureScan-0.1.0-beta.zip) ([GPL 2.0](licenses/feature-scan.txt), its window and log come from [CarPlay Core](https://github.com/nis057489/Sensus-CarPlay-Core)). Lists the equipment settings of the head unit: heated, ventilated and massage seats, driver assistance, locks and more, and shows first what is probably off. **It only reads and cannot turn anything on**, and "off" does not mean that the parts are in the car. What the codes mean is not proven. **A test version: it has not run in a car yet, only in an emulator** |
| Fuel | 0.1.4-beta | 3.0, 3.2 | nis057489 | [Source](sources/Fuel-0.1.4-beta.zip) ([PolyForm Noncommercial](licenses/fuel.txt), made from Weather). [Premium petrol or diesel around the car](docs/fuel/README.md): the cheapest, the nearest, and whether the drive is worth it. Prices in France, Austria and Western Australia, with a free key in Germany, Queensland and South Australia; stations only elsewhere. 0.1.2 runs in a car with a 3.2, where sending a station to the navigation works; diesel is new and not tried in a car yet, and nothing on a 3.0 |
| Lichess | 1.0.0 | 3.0, 3.2 | aaayd | [PolyForm Noncommercial](licenses/lichess.txt). Unofficial client for [Lichess](https://lichess.org): people, its computer, puzzles and TV, a computer that needs no internet, and 1v1 for two people at one screen. Log in with a phone through [this page](https://github.com/aaayd/SensusLichess-login). Name and logo belong to Lichess |
| Lysview | 0.1.0-beta | 3.2 only | Zephyre195 | [lysviewv2.0](https://github.com/Lystic317/lysviewv2.0) ([GPL 2.0](licenses/lysview.txt)). CarPlay in full view, with news, Wikipedia and a browser. For units with CarPlay enabled. A beta, not yet tried in a car |
| RemoteLogger | 0.1.2 | 3.0, 3.2 | aaayd | [SensusRemoteLogger](https://github.com/aaayd/SensusRemoteLogger) ([PolyForm Noncommercial](licenses/remotelogger.txt)). Uploads the logs of all homebrew apps, and those on a USB stick, to **your own** log server (tusd), on the internet or in your home network; there is none in it. A server in the home network has not been tried from a car yet |
| Sensus Capture | SF | 3.0 only | sls13n | [sensus-capture](https://github.com/sls13n/sensus-capture) ([MIT](licenses/sensus-capture.txt)) |
| Weather | 0.1.4 | 3.0, 3.2 | aaayd | [PolyForm Noncommercial](licenses/weather.txt). Forecasts for half and full screen. Weather data by [Open-Meteo](https://open-meteo.com/) and place names by [GeoNames](https://www.geonames.org/) (both CC BY 4.0), pictures by [Meteocons](https://github.com/basmilius/meteocons) (MIT) |

**Betas:** OpenIHU Diagnostics and SensusAuto (Android Auto, IHU 3.2 only) are not proven in a car yet, so they are only on the
[`beta` branch](https://github.com/aaayd/SPAppstore-Repo/tree/beta). To see them in Homebrew: **Repositories**, **Branch**, `beta`.

**IHU 3.0:** Doom and Weather (from 0.1.2 on) and Lichess are built for its processor, and run on an emulated one. Nobody has
tried them in a car with a 3.0 yet. Their older versions are for the 3.2 only: they crash on a 3.0. Android Auto+ for the 3.0
and 3.1 is a test, on the `beta` branch only.

**IHU 3.1:** not listed for now. Which processor it has is not known.

The packages are zips, or `.vbf` files as their authors released them. Installing a `.vbf` needs Homebrew 0.1.16 or later.

Apps run with full access to the head unit. Install only what you trust.

## Add your app

This repository is on by default in Homebrew, so an app in it is listed for everyone. To have yours added, **make a pull request**:

1. Fork this repository and clone your fork.
2. Get [`repo-tool.py`](https://github.com/aaayd/SPAppstore-SampleRepo/blob/main/repo-tool.py) and add your app, a folder, a zip or a `.vbf`:

   ```sh
   python repo-tool.py add . path/to/MyApp --version 1.0.0 --author "you" --summary "What it does" --ihu 3.2
   python repo-tool.py check .
   ```

   `--ihu` names the versions it works on. For 3.0 a native program has to be built for a Cortex-A9: one built for the Cortex-A15 of the 3.2 crashes there. Do not edit `spappstore.json` by hand, and do not commit `repo-tool.py`.
3. Add your app to the table above, with a link to its source and its licence.
4. Open the pull request. Say what the app does, and which IHU versions you have tried it on in a car.

Only send apps that you made or may pass on. For an update, raise `ApplicationVersion`
([how](https://github.com/aaayd/SPAppstore-SampleRepo/blob/main/docs/updating-an-app.md)) and make another pull request.

## Logs

Homebrew, Doom and Weather write their logs to one shared place on the unit, each in a folder of its own, so that they can all be
found together:

```
\HDD3\homebrew\logs\<App>\<program>.log
```

Please have your app do the same, and write nothing private there: any app can read it. [The rules, and a C file that does it for you](https://github.com/aaayd/SPAppstore/blob/main/docs/logging.md).

## Your own repository

You do not need a pull request to publish apps: anyone can add your repository by its name. To make one, see the [sample repository](https://github.com/aaayd/SPAppstore-SampleRepo).
This project is not affiliated with Volvo.

# VPN Test for the Sensus

Finds out whether a WireGuard tunnel can work in an app on a Volvo Sensus head unit. It is **not a VPN yet**, and it has not run in a car.

1. Install it, open it with the car online, and tap **Start the test**. It takes about a minute.
2. Note or photograph the results.
3. Go to another app for two minutes, and come back.
4. For the log, put an empty folder `VpnTest-logs` on a USB stick and leave the stick in for a minute with the app open.

It sends a few small packets to two public servers, `stun.l.google.com` and `stun.cloudflare.com`, only after the tap. They see the car's internet address, which is neither shown nor logged.

| Before | After |
|---|---|
| <img src="start.png" alt="What the test does, and the button that starts it" width="360"> | <img src="done.png" alt="Seven results, all green" width="360"> |

Taken on a PC, so the speeds are not those of a car.

| Part | Why it matters |
|---|---|
| Encrypting | how fast a tunnel could be at most |
| Agreeing on keys | WireGuard does it every two minutes |
| UDP to a high port, to another server | WireGuard is only UDP; also shows which permission the unit wants |
| Big packets | WireGuard's are up to 1452 bytes |
| After 25 s of silence | whether the way back stays open |
| Lost packets | how good the connection is |

## Source and licences

The source is [VPN-Test-0.0.1-test.zip](../../sources/VPN-Test-0.0.1-test.zip). Made from [Weather for Sensus](https://github.com/aaayd/SensusWeather) by aaayd, and under the same licence: [PolyForm Noncommercial 1.0.0](../../licenses/vpn-test.txt).
Required Notice: Copyright (c) 2026 aaayd (https://github.com/aaayd)

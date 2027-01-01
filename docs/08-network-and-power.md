# Network, VPN and power

- **NetworkManager** manages Wi-Fi/Ethernet. The Wi-Fi icon on the bar opens Quick Settings;
  its Wi-Fi page (also Super+Shift+N) lists the networks in range, connects saved ones at once
  and asks for the password of new ones inline (`nmcli dev wifi connect`; a failed join deletes
  the half-made profile). nm-applet is no longer started; `nm-connection-editor` (from
  `network-manager-applet`) stays as "Network Settings…".
- **Tailscale** (`tailscaled.service`) provides the private mesh. It rewrites
  `/etc/resolv.conf`; a `resolv.pre-tailscale-backup.conf` is kept beside it, and
  `systemd-resolvconf` is installed to cooperate.
- **WireGuard:** `wg-quick@wg0.service` is enabled; keys live in
  `/etc/wireguard` (never mirrored). `etc/NetworkManager/conf.d/unmanaged-wg.conf`
  stops NetworkManager from claiming `wg0`.
- **Bluetooth:** `bluez` + `blueman`, service enabled. Quick Settings switches it on/off (`rfkill
  unblock` first) and connects paired devices; pairing a new device is done in blueman-manager,
  whose applet keeps running for the pairing agent (its tray icon is hidden).
- **Containers/k8s:** `docker` (+ buildx, compose) service enabled; `kubectl`
  installed, `~/.kube` is private.
- **Power:** `power-profiles-daemon` for profile switching (the Power Mode tile in Quick Settings
  cycles Power Saver, Balanced, Performance); lid ignored by logind
  and handled by Sway (panel off and `power-saver` while closed, `balanced` when opened);
  swayidle locks at 5 min and blanks at 10.
- **Battery:** Lenovo conservation mode keeps the battery at about 60% while on AC, so it
  does not sit at 100% all day. The EC can forget the setting, so
  `etc/udev/rules.d/90-ideapad-conservation.rules` writes `conservation_mode=1` every time
  `ideapad_acpi` binds at boot. To check it, run `cat /sys/class/power_supply/BAT0/charge_types`:
  it should show `[Long_Life]`. To charge to 100% for a trip:
  `echo 0 | sudo tee /sys/bus/platform/drivers/ideapad_acpi/VPC2004:00/conservation_mode`
  (it turns back on at the next boot). While it is on, the battery on the bar is purple and
  Quick Settings says "held at 60%" (`docs/05`).
- **Battery hibernate:** UPower warns at 40% (low) and 35% (critical), and requests
  hibernation at 30% while discharging. From the repo root, apply the policy with
  `sudo install -m 644 etc/UPower/UPower.conf /etc/UPower/UPower.conf`, then
  `sudo systemctl restart upower.service`. Do this with AC connected and the battery
  above 40%. Hibernation requires working swap and can be blocked by a sleep inhibitor.
- **Time/mirrors:** `systemd-timesyncd`, and `reflector.timer` refreshing the ten
  fastest HTTPS mirrors from South Africa, Germany and the Netherlands (`--country ZA,DE,NL
  --latest 10 --sort rate`).

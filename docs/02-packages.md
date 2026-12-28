# Packages: what is installed and why

105 packages listed in `packages/explicit.txt`, only 3 from the AUR.
Grouped by job:

- **Base:** `base base-devel linux linux-firmware intel-ucode sudo nano vim man-db man-pages`
- **Compositor/desktop:** `sway swayidle swaylock waybar wofi wmenu mako kitty foot xorg-xwayland xdg-desktop-portal-wlr xdg-desktop-portal-gtk polkit-gnome gnome-keyring seahorse`
- **Wayland utilities:** `wl-clipboard cliphist wf-recorder brightnessctl` `grim slurp` (screenshot keys)
  `gammastep` (the Night Light tile)
  `python-gobject python-cairo gtk-layer-shell` (the bar's calendar and Quick Settings panels,
  which also use `playerctl` and the `adwaita-fonts` font; both arrive as dependencies, so they
  are not in the explicit list; `python-cairo` also draws the lock screen picture)
- **Audio:** `pipewire pipewire-alsa pipewire-pulse pipewire-jack wireplumber alsa-utils pavucontrol rtkit`
- **Network:** `networkmanager network-manager-applet tailscale wireguard-tools systemd-resolvconf bluez bluez-utils bluez-obex blueman`
- **Power:** `power-profiles-daemon`
- **Files:** `thunar gvfs file-roller ntfs-3g exfatprogs dosfstools xdg-user-dirs xdg-utils filezilla rsync` `wimlib` (Windows `.wim` images)
- **Dev:** `git github-cli neovim nodejs npm docker docker-buildx docker-compose kubectl ripgrep fd fzf starship htop jq tmux wget`
- **Apps:** `firefox thunderbird mpv kate libreoffice-fresh telegram-desktop brave-bin` (AUR)
- **Fonts:** `ttf-jetbrains-mono ttf-jetbrains-mono-nerd noto-fonts noto-fonts-emoji ttf-dejavu woff2-font-awesome`
- **Maintenance:** `reflector pacman-contrib yay-bin` (AUR)

## Philosophy

No display manager, no desktop environment, no GUI settings daemons. Each
component is a separate small program wired together by the Sway config.
Thunar, pavucontrol, blueman and nm-connection-editor are the only GUI settings tools; the
bar's Quick Settings panel covers everyday use and links to them for the rest.

## Restore

    sudo pacman -S --needed - < packages/explicit.txt   # official repos
    yay -S brave-bin yay-bin                            # foreign packages

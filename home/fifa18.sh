#!/usr/bin/env bash
# Run the FIFA 18 install from the NTFS HDD under Wine.
#   ./fifa18.sh setup   one time (run this FIRST): packages, Wine prefix, DXVK, runtimes, saves link
#   ./fifa18.sh         play (DXVK; run ~/fifa-boost.sh once first for the power cap)
#   FIFA_RENDERER=wined3d ./fifa18.sh   Wine's OpenGL renderer: faster, but hangs the GPU on this
#                                       Intel UHD within 1-3 min (i915 "GPU HANG", 2026-12-25)
#   ./fifa18.sh config  open fifaconfig.exe (resolution / quality)
# Graphics settings live in "$WINEPREFIX/drive_c/users/$USER/Documents/FIFA 18/fifasetup.ini".
set -euo pipefail

GAME_DIR="/media/oll/025C88755C8864EF/FIFA18"   # game files stay on the HDD (NTFS is fine)
SAVES_DIR="/media/oll/escape/FIFA 18"           # Windows "Documents\FIFA 18": settings, squads, career saves
export WINEPREFIX="$HOME/Games/fifa18-prefix"   # prefix MUST be on ext4, never on NTFS
export WINEARCH=win64
export WINEDEBUG="${WINEDEBUG:--all}"         # e.g. WINEDEBUG=err+d3d ./fifa18.sh to see Direct3D errors

setup() {
  sudo pacman -S --needed wine winetricks vulkan-tools gamemode gamescope

  vulkaninfo --summary | grep -q 'Intel' || { echo "Vulkan does not see the Intel GPU" >&2; exit 1; }
  [[ -f "$GAME_DIR/FIFA18.exe" ]] || { echo "Mount the HDD first: $GAME_DIR missing" >&2; exit 1; }

  mkdir -p "$WINEPREFIX"
  wineboot -u
  winetricks -q dxvk vcrun2010 vcrun2013 vcrun2022 d3dcompiler_47
  # The iGPU's "video memory" is system RAM: report 1 GiB so the game keeps its texture budget small.
  wine reg add 'HKCU\Software\Wine\Direct3D' /v VideoMemorySize /t REG_SZ /d 1024 /f

  # Documents\FIFA 18 stays a Linux folder with its own fifasetup.ini (the Windows one selects DX12 and
  # true fullscreen, which crash / render into a corner under Wine); only settings\ (squads, career,
  # tournaments) is linked to the Windows saves.
  local docs="$WINEPREFIX/drive_c/users/$USER/Documents"
  if [[ -L "$docs" ]]; then rm "$docs"; fi          # Wine links Documents to ~/Documents; use a real dir
  mkdir -p "$docs/FIFA 18"
  [[ -d "$SAVES_DIR/settings" ]] || { echo "Mount the saves drive first: $SAVES_DIR/settings missing" >&2; exit 1; }
  # Only the game's data: this folder also holds unrelated videos (~14 GB).
  rsync -a --include='settings/***' --include='fifasetup.ini' --exclude='*' \
    "$SAVES_DIR/" "$HOME/Games/FIFA18-saves-backup-$(date +%F)/"
  ln -sfn "$SAVES_DIR/settings" "$docs/FIFA 18/settings"
  echo "Setup done. Run: $0"
}

require_setup() {
  # system.reg is written by wineboot; drive_c alone can exist from install.sh copying fifasetup.ini.
  if ! command -v wine >/dev/null || [[ ! -f "$WINEPREFIX/system.reg" ]]; then
    echo "Not set up yet. Run once: $0 setup" >&2
    exit 1
  fi
  if [[ ! -d "$WINEPREFIX/drive_c/users/$USER/Documents/FIFA 18/settings" ]]; then
    echo "Saves not reachable: mount the drive holding $SAVES_DIR first." >&2
    exit 1
  fi
}

play() {
  require_setup
  cd "$GAME_DIR"
  # DXVK's d3d11/dxgi are installed in the prefix; "b" makes Wine use its own (WineD3D) instead.
  if [[ "${FIFA_RENDERER:-dxvk}" == wined3d ]]; then
    export WINEDLLOVERRIDES="d3d11,d3d10core,dxgi=b"
  fi

  local avail_gib=$(( $(awk '/^MemAvailable/ {print $2}' /proc/meminfo) / 1048576 ))
  if (( avail_gib < 5 )); then
    echo "Only ${avail_gib} GiB RAM free; the game needs about 4. Close Brave / agent sessions first." >&2
  fi

  local cmd=(wine FIFA18.exe)
  if command -v gamemoderun >/dev/null; then cmd=(gamemoderun "${cmd[@]}"); fi
  # Render at fifasetup.ini's resolution (1280x720; the game refuses anything lower), stretch to the
  # 1920x1080 panel, fullscreen. Linear scaling, not FSR: FSR's extra pass costs this iGPU real fps.
  # fifasetup.ini has FULLSCREEN = 1 for this: the game's windowed mode loses 22 px to a caption, and
  # its fullscreen without gamescope (bare sway/Xwayland) draws into the top-left corner.
  if command -v gamescope >/dev/null; then
    local ini="$WINEPREFIX/drive_c/users/$USER/Documents/FIFA 18/fifasetup.ini"
    local w h
    w=$(awk -F' = ' '/^RESOLUTIONWIDTH/ {print $2 + 0}' "$ini")
    h=$(awk -F' = ' '/^RESOLUTIONHEIGHT/ {print $2 + 0}' "$ini")
    cmd=(gamescope -w "$w" -h "$h" -W 1920 -H 1080 -f -F linear -- "${cmd[@]}")
  fi
  # Own systemd scope: started from an ollagi terminal, the game would otherwise share that session's
  # group, and the ollagi RAM watcher freezes the whole group (game included) when memory runs low.
  exec systemd-run --user --scope --collect --quiet --slice=app-games.slice \
    --unit="fifa18-$(date +%s)" -- "${cmd[@]}"
}

config() {
  require_setup
  cd "$GAME_DIR"
  exec wine fifaconfig.exe
}

case "${1:-play}" in
  setup)  setup ;;
  config) config ;;
  play)   play ;;
  *) echo "usage: $0 [setup|play|config]" >&2; exit 2 ;;
esac

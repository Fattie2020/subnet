#!/bin/bash
# run.command — the band double-clicks this file to make its contact list.
# It runs every step in order and stops at the first error, so the band never has to type a command.
# Each step still writes its own file in data/out/, so a person can look between steps.

cd "$(dirname "$0")" || exit 1
set -e

# The kit checks itself: every file must match its fingerprint in SHA256SUMS.txt. Done once, then remembered.
if [ -f SHA256SUMS.txt ] && [ ! -f kit_checked.txt ]; then
    echo "Checking that the kit is complete and unchanged (about 20 seconds)..."
    if shasum -a 256 -c --quiet SHA256SUMS.txt; then
        date > kit_checked.txt
        echo "The kit is complete. Good."
    else
        echo "Some files are damaged or changed (see above). Please delete this folder and download"
        echo "the kit again, only from the user SUBNET. Nothing was sent anywhere."
        read -r -p "You can close this window."
        exit 1
    fi
fi

# In a kit, the private work lives in Documents/Subnet, not in the kit: the kit folder is shared on
# Soulseek, and a new kit replaces it. Shortcuts to the kit's scripts, model and logos make every path work.
if [ -f SHA256SUMS.txt ]; then
    kit=$(pwd)
    home_folder="$HOME/Documents/Subnet"
    mkdir -p "$home_folder"
    for part in scripts model assets; do ln -sfn "$kit/$part" "$home_folder/$part"; done
    cd "$home_folder"
    echo "Your private files are in Documents/Subnet. Your finished list goes to Documents/Subnet/My contacts."
fi
mkdir -p data/out  # Soulseek does not share empty folders

# The name, drawn from left to right in light dots, made from the logo (assets/subnet.png). Only for the look.
export LC_ALL=en_US.UTF-8
banner=()
while IFS= read -r line; do banner+=("$line"); done < assets/banner.txt
for line in "${banner[@]}"; do echo; done
for width in $(seq 2 2 62); do
    printf '\033[%dA' "${#banner[@]}"
    for line in "${banner[@]}"; do printf '%s\033[K\n' "${line:0:$width}"; done
    sleep 0.03
done
echo "                      booking contacts"
echo

# Without this, the window closes at the first error and the band never sees the message.
trap 'echo; echo "Something went wrong. Read the message above. Your files in data/out/ are kept."; echo "Fix the problem and double-click run.command again."; read -r -p "You can close this window."' ERR

# The AI part (mlx) works only on a Mac with an Apple chip (M1 or newer).
if [ "$(uname -m)" != "arm64" ]; then
    echo "This computer has no Apple chip (M1 or newer). The AI step cannot run here."
    echo "Ask someone in your group with a newer Mac, or ask the Subnet moderators for help."
    read -r -p "You can close this window."
    exit 1
fi

# uv runs the Python scripts. If it is missing, we offer to install it (a small free program, about 1 minute).
export PATH="$HOME/.local/bin:$PATH"
if ! command -v uv > /dev/null; then
    # A Mac window with two buttons, so nobody has to type.
    answer=$(osascript -e 'button returned of (display dialog "Subnet needs a small free helper called uv. It runs the scripts and takes about one minute to install." buttons {"Not now", "Install"} default button 2 with title "Subnet")' || true)
    if [ "$answer" != "Install" ]; then
        echo "OK, nothing was installed. Double-click run.command again when you are ready."
        read -r -p "You can close this window."
        exit 0
    fi
    curl -LsSf https://astral.sh/uv/install.sh | sh
fi

uv run --no-project python scripts/settings.py

# Measure each step, to see where the time goes. The times are also kept in data/out/times.txt.
echo "Run of $(date)" > data/out/times.txt
timed() {
    start=$SECONDS
    "$@"
    took=$((SECONDS - start))
    echo "   took $((took / 60)) min $((took % 60)) s"
    echo "${@: -1}: $((took / 60)) min $((took % 60)) s" >> data/out/times.txt
}

echo "Step 1 of 5: read the emails"
timed uv run --no-project python scripts/extract.py
echo "Step 2 of 5: remove robots and newsletters"
timed uv run --no-project python scripts/filter.py
echo "Step 3 of 5: collect a few emails for each contact"
timed uv run --no-project python scripts/bodies.py
free_gb=$(df -g . | tail -1 | awk '{print $4}')
if [ "$free_gb" -lt 6 ]; then
    echo "Only $free_gb GB is free on this disk. The AI model needs about 6 GB. Free some space and start again."
    read -r -p "You can close this window."
    exit 1
fi
echo "Step 4 of 5: the AI reads the emails (this can take 15 to 60 minutes; let your computer rest)"
timed caffeinate -i uv run --no-project --with mlx-lm --with outlines python -u scripts/classify.py
echo "Step 5 of 5: fill gaps from colleagues at the same place"
timed uv run --no-project python scripts/colleagues.py

echo
echo "The AI is done. Now check its answers on the review page in your browser."
uv run --no-project python scripts/review_server.py

#!/usr/bin/env bash

sudo groupadd -r autologin
sudo gpasswd -a unrared autologin

# To autologin to the Xubuntu Desktop X Server
sudo rm -f /etc/lightdm/lightdm.conf
sudo ln -s $HOME/combat/.xubuntu/lightdm.conf \
  /etc/lightdm/lightdm.conf

# Run the game from boot, as a systemd service (vukery-combat): it waits for
# the X Server, and starts again if it stops. `uv run vuk off` stops it.
# (It replaces the old desktop autostart, which would start a second copy.)
rm -f $HOME/.config/autostart/mpf.desktop
cd $HOME/combat && uv run vuk on

# Prevents a serial error with some hardware
sudo usermod -a -G dialout unrared
# Probably prevents full minute delay when not
# connected to the internet (unconfirmed)
sudo sed -i -e 's/NM_ONLINE_TIMEOUT=60/NM_ONLINE_TIMEOUT=5/g' \
  /etc/systemd/system/network-online.target.wants/NetworkManager-wait-online.service

# Remap Caps Lock to Backspace for VIM
sudo sed -i -e 's/XKBOPTIONS=\"\"/XKBOPTIONS=\"caps:backspace\"/g' /etc/default/keyboard
sudo dpkg-reconfigure keyboard-configuration

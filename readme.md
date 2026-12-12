# meow_d's dotfiles
personal dotfiles, managed using yadm, not intended for public use obviously. screenshots are probably outdated because i'm lazy, but the dots themselves are probably up-to-date because i need them to sync between my laptops.

![screenshot](<.yadm/images/Screenshot from 2026-11-28 16-01-07.png>)

## setup
- os:
  - fedora workstation

- desktop:
  - niri
  - mako
  - walker
  - waybar
  - wlogout
  - [mizuena wallpaper by ルシュ](https://www.pixiv.net/en/artworks/109913151)

- terminal:
  - kitty
  - fish
  - starship
  - fastfetch

- editor:
  - vscode (config not in repo)
  - neovim
  - neovim with neovide

- font:
  - monofoki nerd font
  - caveat
  - caveat brush
  - mononoki nerd font (not in repo)

- apps:
  - yt-dlp
  - aria2
  - mpv

## install
for my own reference, don't actually expect this to work

```sh
# packages
sudo rpm --import https://packages.microsoft.com/keys/microsoft.asc
echo -e "[code]\nname=Visual Studio Code\nbaseurl=https://packages.microsoft.com/yumrepos/vscode\nenabled=1\nautorefresh=1\ntype=rpm-md\ngpgcheck=1\ngpgkey=https://packages.microsoft.com/keys/microsoft.asc" | sudo tee /etc/yum.repos.d/vscode.repo > /dev/null
sudo dnf copr enable atim/starship
dnf config-manager addrepo --from-repofile=https://download.opensuse.org/repositories/home:TheLocehiliosan:yadm/Fedora_$(rpm -E %fedora)/home:TheLocehiliosan:yadm.repo
sudo dnf install https://mirrors.rpmfusion.org/free/fedora/rpmfusion-free-release-$(rpm -E %fedora).noarch.rpm https://mirrors.rpmfusion.org/nonfree/fedora/rpmfusion-nonfree-release-$(rpm -E %fedora).noarch.rpm
sudo dnf config-manager setopt fedora-cisco-openh264.enabled=1
sudo dnf install -y code starship yadm fish kitty micro util-linux-user wl-clipboard git-credential-libsecret git syncthing adw-gtk3-theme brightnessctl qt5ct qt6ct niri mako zoxide ibus-panel nvim gstreamer1-plugin-openh264 mozilla-openh264 krita

# clone dotfiles and setup
yadm clone https://github.com/meow-d/dotfiles
systemctl --user daemon-reload
systemctl --user add-wants niri.service mako waybar swaybg swayidle ibus # i think this works?

# flatpak
flatpak remote-add --if-not-exists flathub https://flathub.org/repo/flathub.flatpakrepo
flatpak remote-delete fedora

# misc
git config --global credential.helper libsecret
echo "QT_QPA_PLATFORMTHEME=qt5ct" | sudo tee -a /etc/environment > /dev/null
fisher install kidonng/zoxide.fish
```

## included but no longer using
- desktop:
  - fuzzel
  - kde plasma
    - i gotta be honest i'm not sure if the correct files are added, kde configs are a mess
    - modified the chromeos theme's window decoration, to match terminal theme
  - latte dock

- terminal:
  - zsh
  - bash
  - wezterm

- editor:
  - micro
    - atom one dark theme, but modified to use the terminal's background for the ✨ blur ✨
    - made a plugin to emulate the `ctrl + l` behaviour of vscode

- apps:
  - gimp

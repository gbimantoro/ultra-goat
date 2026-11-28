---
name: linux-user-install
description: "Install dev tools on Linux without sudo via tarball."
version: "1.0.0"
author: "hermes-agent"
license: "MIT"
metadata:
  hermes:
    tags: [linux, install, devops, sudo-less, tarball, user-space]
    related_skills: [systemd-service-management, disk-space-cleanup]
---

# Linux User-Space Software Installation

Install large development tools (IDEs, runtimes, SDKs) on Linux when sudo is unavailable or requires a password. The core pattern: download official tarball, extract to home directory, symlink in ~/.local/bin.

## When to Use

- User asks to install an IDE, runtime, SDK, or large dev tool on Linux
- `sudo -n true` fails (password required or not configured)
- snap/flatpak not available or also require sudo
- System is Ubuntu/Debian-based (Zorin, Mint, Pop!_OS, etc.)

## Workflow

### 1. Pre-flight checks
- Detect OS: `cat /etc/os-release`
- Detect arch: `uname -m` (most tools need x86_64)
- Check existing installations: search PATH, /opt, snap, flatpak
- Check sudo availability: `sudo -n true 2>&1`
- Check if ~/.local/bin is in PATH: `echo $PATH | tr ':' '\n' | grep ".local/bin"`

### 2. Preferred install methods (in order)
1. **snap/flatpak** (cleanest, but needs sudo)
2. **User-space tarball** (no sudo needed -- primary fallback)
3. **Binary download** (single executables like Go, Rust, Node)

### 3. User-space tarball install pattern
```bash
# Download to ~/Downloads
cd ~/Downloads
wget -O <name>-linux.tar.gz "<official-url>"

# Extract to home directory
cd ~
tar -xzf ~/Downloads/<name>-linux.tar.gz

# Create symlink for PATH access
ln -sf ~/<extracted-dir>/bin/<launcher> ~/.local/bin/<name>

# Clean up tarball
rm ~/Downloads/<name>-linux.tar.gz
```

### 4. First-launch verification
- Run `<name> --version` or `<name> --help` to confirm
- Note any setup wizards or post-install steps

## Pitfalls

### Google/redirector URLs return HTML instead of tarballs
curl follows redirects but can get HTML error pages. Use wget with `-O` which handles redirects better. Always verify the downloaded file:
```bash
file <downloaded-file>  # Should say "gzip compressed data" not "HTML document"
ls -lh <downloaded-file>  # Should be >100MB for IDEs, not a few KB
```

### Version URLs may 404
Not all version numbers are available. If a specific version fails:
- Search the web for the latest stable version
- Try the previous major version
- Use the snap/flatpak version as reference for what exists

### ~/.local/bin not in PATH
Create it and add to shell profile:
```bash
mkdir -p ~/.local/bin
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc
```

### Disk space
Large IDEs (Android Studio, IntelliJ) are 1.4-1.5GB downloads, extract to ~2-3GB. Clean up tarballs immediately after extraction.

### AppImage: symlink, don't copy
AppImages self-mount from their own path (and `--service`/headless modes re-exec from the mount). Copying an AppImage to a new location breaks self-mounting — run it in place or **symlink** the original. Keep the AppImage at a stable path, not `/tmp`.

### Foreground daemons: don't background with `&` in a foreground tool call
Many "run as service" binaries (e.g. `rustdesk --service`) stay in the foreground and do NOT fork. Launching them with `&` inside a foreground terminal call hangs until timeout — use the terminal tool's `background=true` mode and verify with a separate `pgrep`/`ss` call.

## Examples

### Gradle (Build tool for JVM/Android)
- **Download**: `https://services.gradle.org/distributions/gradle-8.12-bin.zip` (or latest version)
- **Extract to**: `~/gradle/gradle-8.12/`
- **Symlink**: `ln -sf ~/gradle/gradle-8.12/bin/gradle ~/.local/bin/gradle` or add `~/gradle/gradle-8.12/bin` to PATH
- **Verification**: `gradle --version`
- **Note**: No sudo needed. Extract to user home, not `/opt/` (permission denied)

### Android Studio (Zorin OS / Ubuntu-based)
> Full details in [references/android-studio-linux.md](references/android-studio-linux.md)

- **Working URL pattern**: `https://redirector.gvt1.com/edgedl/android/studio/ide-zips/<version>/android-studio-<version>-linux.tar.gz`
- **Confirmed version**: 2025.1.3.7 (Narwhal 3 Feature Drop)
- **Extracts to**: ~/android-studio/
- **Launch**: `~/android-studio/bin/studio.sh` or symlink as `android-studio`
- **Bundled**: OpenJDK 21 (JBR) -- no separate Java needed
- Snap alternative: `sudo snap install android-studio --classic` (requires sudo)

### JetBrains IDEs (IntelliJ, WebStorm, PyCharm)
- Same pattern, download from `https://www.jetbrains.com/intellij-repository/releases/`
- Extracts to ~/idea-IU-<build>/ or similar
- All bundle JetBrains Runtime (JBR), no separate Java needed

### Remote Desktop (AnyDesk / RustDesk)
- **Wayland warning**: AnyDesk does NOT support Wayland for screen sharing. If `loginctl show-session <sid> -p Type` returns `Type=wayland`, use **RustDesk** instead. AnyDesk works only on X11 sessions.
- **RustDesk (Wayland-compatible, recommended)**:
  - **Flatpak install**: `flatpak install -y flathub com.rustdesk.RustDesk`
  - **Get ID**: `flatpak run com.rustdesk.RustDesk --get-id` (returns 9-digit address)
  - **Config**: `~/.var/app/com.rustdesk.RustDesk/config/rustdesk/RustDesk.toml`
  - **Unattended access**: Set permanent password in app UI under Settings → Security
  - **AppImage (no sudo, no flatpak)**: Download `rustdesk-<ver>-x86_64.AppImage` from GitHub releases, `chmod +x`, run directly. See [references/rustdesk-appimage-daemon.md](references/rustdesk-appimage-daemon.md) for the service-mode gotcha.
- **AnyDesk (X11 only)**:
  - **Flatpak install**: `flatpak install flathub com.anydesk.Anydesk`
  - **Tarball URL**: `https://download.anydesk.com/linux/anydesk-8.0.4-amd64.tar.gz` (no sudo needed)
  - **Service start**: `flatpak run com.anydesk.Anydesk --service` (background)
  - **Getting the ID**: `--get-id` returns `SERVICE_NOT_RUNNING` even when service IS running (flatpak sandbox isolation). **Read from config instead**:
    ```bash
    grep "ad.anynet.id" ~/.anydesk/system.conf
    ```
    The `ad.anynet.id` value is the 10-digit AnyDesk address.
  - **Tarball version cannot connect** to the flatpak service — they use separate data dirs. Don't mix installations.

### Self-Hosted RustDesk Server (via Tailscale)\n- Full recipe in `references/self-hosted-ai-platform-deployment:references/rustdesk-self-hosted-server.md`\n- Quick: Docker hbbs + hbbr with `network_mode: host`, bind to Tailscale IP\n- Client config in `~/.var/app/com.rustdesk.RustDesk/config/rustdesk/RustDesk.toml` — add `[options]` section with `custom-rendezvous-server`, `relay-server`, and `key` from `data/id_ed25519.pub`

### Node.js (JavaScript runtime)\n- **Download**: https://nodejs.org/dist/v24.20.0/node-v24.20.0-linux-x64.tar.xz (check for latest version)\n- **Extract to**: `~/node24/`\n- **Setup PATH**: `export PATH=\"$HOME/node24/bin:$PATH\"` (add to shell profile for permanence)\n- **Verification**: `node --version && npm --version`\n- **Note**: Use Corepack to manage package manager versions: `corepack enable && corepack prepare pnpm@10.33.2 --activate`

### Node.js (JavaScript runtime)\n- **Download**: https://nodejs.org/dist/v24.20.0/node-v24.20.0-linux-x64.tar.xz (check for latest version)\n- **Extract to**: `~/node24/`\n- **Setup PATH**: `export PATH=\"$HOME/node24/bin:$PATH\"` (add to shell profile for permanence)\n- **Verification**: `node --version && npm --version`\n- **Note**: Use Corepack to manage package manager versions: `corepack enable && corepack prepare pnpm@10.33.2 --activate`

### Node.js (JavaScript runtime)\n- **Download**: https://nodejs.org/dist/v24.20.0/node-v24.20.0-linux-x64.tar.xz (check for latest version)\n- **Extract to**: `~/node24/`\n- **Setup PATH**: `export PATH=\"$HOME/node24/bin:$PATH\"` (add to shell profile for permanence)\n- **Verification**: `node --version && npm --version`\n- **Note**: Use Corepack to manage package manager versions: `corepack enable && corepack prepare pnpm@10.33.2 --activate`

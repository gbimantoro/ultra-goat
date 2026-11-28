# Android Studio Linux Installation Notes

## Download URLs

### Google redirector pattern
```
https://redirector.gvt1.com/edgedl/android/studio/ide-zips/<version>/android-studio-<version>-linux.tar.gz
```
- Redirects to `r*---sn-*.gvt1.com` CDN, then to `dl.google.com`
- Some versions return 404 at dl.google.com even after redirect

### Confirmed working versions (as of 2026-09)
| Version | Codename | Status |
|---------|----------|--------|
| 2025.1.3.7 | Narwhal 3 Feature Drop | Stable, verified download |

### Version naming convention
- `2025.X.Y.Z` = Year.Major.Patch.Hotfix
- Google's naming: Panda (2025.3.x), Narwhal (2025.1.x), Quail (2026.1.x)

## Post-install layout

```
~/android-studio/
  bin/studio.sh      # Main launcher
  jbr/               # Bundled JetBrains Runtime (OpenJDK 21)
  lib/               # IDE libraries
  plugins/           # Bundled plugins
  product-info.json  # Version metadata
```

## No separate Java needed
Android Studio bundles JetBrains Runtime (JBR) with OpenJDK 21.
Do NOT install openjdk separately for the IDE itself.

## SDK setup (first launch)
The Setup Wizard handles:
1. Android SDK download (to ~/Android/Sdk by default)
2. Emulator images (requires KVM for hardware acceleration)
3. Build tools and platform tools
4. SDK licenses acceptance

## Snap alternative (requires sudo)
```
sudo snap install android-studio --classic
```
- Always gets the latest stable version
- Auto-updates via snap
- Install location: /snap/android-studio/current/

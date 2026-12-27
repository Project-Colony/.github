<h3 align="center">
	<img src="https://avatars.githubusercontent.com/u/257101280?s=200&v=4" width="100" alt="Logo"/><br/>
	<img src="https://raw.githubusercontent.com/catppuccin/catppuccin/main/assets/misc/transparent.png" height="30" width="0px"/>
	Colony
	<img src="https://raw.githubusercontent.com/catppuccin/catppuccin/main/assets/misc/transparent.png" height="30" width="0px"/>
</h3>

<div align="center">

**Small, focused desktop apps for Linux, installed and kept up to date by one launcher.**

</div>

<h6 align="center">
  <a href="#-the-apps">Apps</a>
  ·
  <a href="#-philosophy">Philosophy</a>
  ·
  <a href="#-tech-stack">Tech Stack</a>
  ·
  <a href="#-theming">Theming</a>
  ·
  <a href="#-contributing">Contributing</a>
</h6>

<p align="center">
	<a href="https://github.com/Project-Colony"><img src="https://img.shields.io/badge/organization-Project--Colony-b4befe?style=for-the-badge&logo=github&logoColor=cdd6f4&labelColor=1e1e2e" alt="Organization"></a>
	<a href="https://github.com/Project-Colony/Colony"><img src="https://img.shields.io/badge/built%20with-Rust-fab387?style=for-the-badge&logo=rust&logoColor=cdd6f4&labelColor=1e1e2e" alt="Built with Rust"></a>
	<a href="#-license"><img src="https://img.shields.io/badge/license-GPL--3.0-a6e3a1?style=for-the-badge&logoColor=cdd6f4&labelColor=1e1e2e" alt="License: GPL-3.0"></a>
</p>

&nbsp;

<p align="center">
Colony is an ecosystem of small, focused desktop utilities, nearly all of them built with Rust.<br/>
Instead of one monolithic tool that does everything poorly, Colony offers a curated set of apps,<br/>
each designed to do one thing well, with native performance and themeable interfaces.
</p>

<p align="center">
The <a href="https://github.com/Project-Colony/Colony">Colony launcher</a> ties them together: it installs, updates and launches<br/>
every app that publishes a <code>colony.json</code> manifest and a release build it can match to your platform,<br/>
and lists the apps already on your system alongside them.
</p>

&nbsp;

<h3 align="center">🧩 The Apps</h3>

<div align="center">

| App | What it does | Builds | In Colony |
|:---|:---|:---:|:---:|
| **[Colony](https://github.com/Project-Colony/Colony)** | Launcher and app store for the whole ecosystem | Linux · Windows · macOS | it *is* the store |
| **[Eidos](https://github.com/Project-Colony/Eidos)** | Native Linux mod manager for Bethesda games: mods are merged into a private, per-launch FUSE view, so the game directory is never touched | Linux | ✅ |
| **[Colony Firewall Control](https://github.com/Project-Colony/Colony-Firewall-Control)** | Application-aware outbound firewall, a Rust port of opensnitch that asks one question per program, with a CLI and a tray companion. Colony installs the app; the daemon comes from the AUR or the release archive | Linux | ✅ app only |
| **[Raven](https://github.com/Project-Colony/Raven)** | Experimental: runs Windows programs from Linux against a real Windows installation mounted as C:, with Wine kept only at the syscall boundary | Linux | ✅ |
| **[Grape](https://github.com/Project-Colony/Grape)** | Music player for the music you already own: your folder is the library, with tag and cover art reading | Linux · Windows · macOS | ✅ |
| **[SphereCord](https://github.com/Project-Colony/SphereCord)** | Discord client (a fork of Equibop) with Equicord preinstalled and the Colony palettes bundled in | Linux · Windows | ✅ Linux |
| **[Spotter](https://github.com/Project-Colony/Spotter)** | Game library tracker: imports Steam, GOG, Epic, Xbox and PlayStation, follows playtime and achievements | Linux · Windows · macOS | ✅ |
| **[D1Gg2r](https://github.com/Project-Colony/D1Gg2r)** | System monitor: live CPU, memory, disk, network, temperature, GPU and processes, with persistent history | Linux · Windows · macOS | ✅ |
| **[orCAL](https://github.com/Project-Colony/orCAL)** | Desktop calculator, in a phone-shaped window or a tablet one with a scientific keypad | Linux · Windows · macOS | ✅ |
| **[SAM · Colony Edition](https://github.com/Project-Colony/SAM-Colony-Edition)** | Steam achievement manager: browse, unlock and edit the stats of games you own | Linux · Windows · macOS | ✅ |
| **[Lilypad](https://github.com/Project-Colony/Lilypad-Vault)** | Local-first password manager: several encrypted vaults, with a desktop app, a terminal interface and a command-line client sharing one core | Linux · Windows · macOS | ✅ |
| **[Collector](https://github.com/Project-Colony/Collector)** | Terminal system monitor: CPU, memory, disks, network and processes, live in any terminal, locally or over SSH | Linux · Windows · macOS | ✅ |
| **[MemoryStick](https://github.com/Project-Colony/MemoryStick)** | Markdown viewer that renders a file the way GitHub does, with highlighted code, math, Mermaid diagrams and a table of contents | Linux · Windows · macOS | ✅ |
| **[Xion](https://github.com/Project-Colony/Xion)** | File explorer with tabs, a sidebar of drives and favourites, and list and grid views | Linux · Windows | ✅ |
| **[Oasis](https://github.com/Project-Colony/Oasis)** | Current weather in a native notification, one hotkey away: a small background program with no window, and no account or API key | Linux · Windows · macOS | ✅ |
| **[Exospine](https://github.com/Project-Colony/Exospine)** | Portable desktop email client for IMAP, Gmail and Outlook accounts | Linux · Windows · macOS | ✅ |
| **[Overdrive](https://github.com/Project-Colony/Overdrive)** | Library for local videos, images, audio and text, with your own tags, filters and visual previews | Linux · Windows · macOS | not yet |
| **[KayaBot](https://github.com/Project-Colony/KayaBot)** | Media renamer: gives films and episodes clean names, looked up in TMDB, TheTVDB, TVmaze and OMDb | Linux · Windows · macOS | ✅ |
| **[DoroCord](https://github.com/Project-Colony/DoroCord)** | Client mod for Discord Phoenix, Discord's native Rust client; a fork of Sunbird | Linux · Windows | not yet |
| **[Artemis](https://github.com/Project-Colony/Artemis)** | Chat client with servers, channels and encrypted direct messages, on a relay you can host. Early prototype | Linux · Windows · macOS | ✅ |
| **[Avalon](https://github.com/Project-Colony/Avalon)** | Writing studio for novels, scripts and other long projects | Linux · Windows · macOS | ✅ |
| **[Roxanne](https://github.com/Project-Colony/Roxanne)** | Keyboard-first code editor without an IDE around it | Linux · Windows · macOS | ✅ |
| **[GitSpace](https://github.com/Project-Colony/GitSpace)** | Git client for people whose repositories live on both GitHub and GitLab | Linux · Windows · macOS | ✅ |
| **[Shift](https://github.com/Project-Colony/Shift)** | Image viewer for going through a folder from the keyboard | Linux · Windows · macOS | ✅ |

</div>

<p align="center">
Also in development, with nothing to install yet: <a href="https://github.com/Project-Colony/Levoire">Levoire</a> (comics and manhwa reader),
<a href="https://github.com/Project-Colony/Photogenic">Photogenic</a> (screenshots), <a href="https://github.com/Project-Colony/Tetrapod">Tetrapod</a> (file transfer on the local network),<br/>
<a href="https://github.com/Project-Colony/Tachy">Tachy</a> (clipboard history), <a href="https://github.com/Project-Colony/Providence">Providence</a> (encrypted backups)
and <a href="https://github.com/Project-Colony/Gigas">Gigas</a> (disk usage).
</p>

> **Status:** Colony installs and updates every app in the table except Overdrive and DoroCord, which have their own
> downloads. It takes SphereCord on Linux only, and the app of Colony Firewall Control without its daemon. Every app Colony
> installs, and Colony itself, ships release builds signed with the organization's ed25519 key. Linux is the supported
> platform, where the released apps are developed and tested. Windows and macOS builds are best-effort and are not
> code-signed: the shared release workflow can add Authenticode through SignPath, but no app has turned it on yet, and
> macOS builds are not notarized, so expect SmartScreen and Gatekeeper warnings.

&nbsp;

<h3 align="center">🧱 Infrastructure</h3>

<div align="center">

| Repository | What it is |
|:---|:---|
| **[Project-Colony-Resources](https://github.com/Project-Colony/Project-Colony-Resources)** | Shared design tokens and UI conventions, the `colony-ui` crate, the `colony.json` schema, the shared release signing workflow and the repository templates |
| **[nix](https://github.com/Project-Colony/nix)** | Nix flake that packages Colony apps and tracks their releases automatically (SphereCord today) |
| **[Arch-Colony](https://github.com/Project-Colony/Arch-Colony)** | Arch-derived Linux distribution (not a fork) with a signed `[colony]` repository and the hardened kernel; early, with an installable ISO. Of the Colony apps, `[colony]` ships only Colony Firewall Control so far; the rest is the distribution's own tooling (installer, `colonyctl`, keyring, mirrorlist) and `paru` |

</div>

&nbsp;

<h3 align="center">🧠 Philosophy</h3>

<p align="center">
<b>One app, one purpose</b>: each Colony tool solves a single problem with clarity and precision.<br/>
No feature bloat, no hidden complexity.
</p>

<p align="center">
<b>Native performance matters</b>: nearly everything is built in Rust.<br/>
Startup is instant, memory usage is minimal, and your CPU stays cool.
</p>

<p align="center">
<b>Beauty is not optional</b>: Colony, Eidos, Raven, Grape, D1Gg2r, Xion, Spotter, Lilypad, KayaBot, Roxanne,<br/>
GitSpace, Shift and Colony Firewall Control share one theme library, <code>colony-ui</code>,<br/>
so a palette looks the same wherever you meet it.<br/>
Tools should look as good as they work.
</p>

<p align="center">
<b>Linux first, honestly</b>: Linux is where the apps are built, used daily and tested.<br/>
Several apps also ship Windows and macOS builds from the same source, on Apple Silicon and Intel alike;<br/>
those are best-effort, and bug reports from them are welcome.
</p>

&nbsp;

<h3 align="center">🛠 Tech Stack</h3>

<div align="center">

| Layer | Technology |
|:-----:|:----------:|
| **Language** | Rust · TypeScript · JavaScript |
| **UI frameworks** | Iced, egui, Ratatui, Tauri, Electron |
| **Data** | SQLite (via rusqlite), TOML and JSON on disk |
| **Secrets** | OS keyring (Secret Service, Credential Manager, Keychain) |
| **System access** | FUSE and mount namespaces, NFQUEUE and eBPF, NVML (NVIDIA), sysfs (AMD/Intel) |
| **Platforms** | Linux (supported), Windows and macOS (best-effort) |
| **Release** | GitHub Actions, release-please, AUR, Nix |

</div>

&nbsp;

<h3 align="center">🎨 Theming</h3>

<p align="center">
The launcher ships <b>59 palettes across 26 families</b> from <code>colony-ui</code>, compiled into the binary:<br/>
no theme files to download, no runtime parsing.
</p>

<table align="center">
<tr>
<td align="center">🐱 <b>Catppuccin</b><br/><sub>Latte · Frappé · Macchiato · Mocha</sub></td>
<td align="center">🪵 <b>Gruvbox</b><br/><sub>Light · Dark</sub></td>
<td align="center">❄️ <b>Nord</b><br/><sub>Dark · Light</sub></td>
<td align="center">🌊 <b>Kanagawa</b><br/><sub>Light · Dark · Journal · Dragon</sub></td>
</tr>
<tr>
<td align="center">🌃 <b>Tokyo Night</b><br/><sub>Night · Day</sub></td>
<td align="center">🌹 <b>Rosé Pine</b><br/><sub>Main · Moon · Dawn</sub></td>
<td align="center">🌲 <b>Everforest</b><br/><sub>Dark · Light</sub></td>
<td align="center">🧛 <b>Dracula</b><br/><sub>Dark · Light</sub></td>
</tr>
</table>

<p align="center">
<sub>...and Everblush, Solarized, One Dark, Monokai Pro, Ayu, Material, Flexoki, Nightfox, Sonokai,<br/>
Oxocarbon, Night Owl, Iceberg, Horizon, Melange, Synthwave '84, Modus, Parchment, and a fan-made Stellar Blade set.</sub>
</p>

<p align="center">
Each theme combines with <b>8 accent colors</b>. SphereCord bundles 57 of the 59 palettes as Discord themes<br/>
(all but Kanagawa Dragon and Parchment), so your Discord client matches the rest of the desktop.
</p>

<p align="center">
Colony, D1Gg2r, Eidos, Grape, MemoryStick, orCAL, Spotter and Xion offer a high-contrast mode,<br/>
and Colony, MemoryStick and orCAL can also switch the interface to the OpenDyslexic font they bundle.<br/>
Grape offers the same switch, and uses OpenDyslexic when the font is installed on the system.
</p>

&nbsp;

<h3 align="center">🔏 Signed Releases</h3>

<p align="center">
Colony verifies its own updates against an <b>ed25519 public key compiled into the binary</b>,<br/>
together with a signed <code>.meta</code> file that names the version, the file and its SHA-256.<br/>
It refuses to install anything that fails: a missing, malformed or invalid signature<br/>
aborts the update instead of trusting it.
</p>

<p align="center">
Every app Colony installs publishes detached signatures and a signed <code>.meta</code> file against that same key.<br/>
Where its manifest declares <code>"signed": true</code>, a missing signature aborts the install.<br/>
Once an app has been installed with a verified signature or <code>.meta</code> file, the launcher<br/>
refuses a later build without it: a repository cannot quietly stop signing.
</p>

&nbsp;

<h3 align="center">🌍 Internationalization</h3>

<p align="center">
Interface translations are compiled into each binary:<br/>
no language packs to download and no external files.
</p>

<p align="center">
D1Gg2r offers <b>50 selectable languages</b> (falling back to English where a translation is incomplete),<br/>
and Overdrive has eight. Colony, Collector, Colony Firewall Control, Eidos, GitSpace, Grape, KayaBot, Lilypad,<br/>
MemoryStick, Oasis, orCAL, Raven, SAM · Colony Edition, Shift, Spotter and Xion are bilingual in <b>English and French</b>.<br/>
The other released apps are in English, except SphereCord and DoroCord, which show Discord's own interface<br/>
in the language set in Discord.
</p>

&nbsp;

<h3 align="center">🗺 Roadmap</h3>

<p align="center">Here's what's ahead:</p>

<p align="center">
◇ First releases for the apps still in development<br/>
◇ Code-signed Windows builds<br/>
◇ Wider translation coverage across the ecosystem<br/>
◇ More packages in the Nix flake and the Arch Colony repository<br/>
◇ Community-contributed apps and themes
</p>

&nbsp;

<h3 align="center">👐 Contributing</h3>

<p align="center">
Colony is open to contributions!<br/>
Whether it's bug fixes, new utilities, theme additions, or translations, all help is welcome.
</p>

<p align="center">
Each app lives in its own repository under the <a href="https://github.com/Project-Colony">Project-Colony</a> organization.<br/>
Pick one, open an issue or submit a PR. Themes live in <a href="https://github.com/Project-Colony/Project-Colony-Resources">Project-Colony-Resources</a>.
</p>

<p align="center">
Found a security problem? Please report it privately, as described in our <a href="https://github.com/Project-Colony/.github/blob/main/SECURITY.md">security policy</a>.
</p>

&nbsp;

<h3 align="center">📄 License</h3>

<p align="center">
All Project Colony apps are licensed under the <b>GNU General Public License v3.0 or later</b> (GPL-3.0-or-later),<br/>
except SAM · Colony Edition, which is GPL-3.0, inherited from upstream <a href="https://github.com/jsnli/Samira">Samira</a>,<br/>
and DoroCord, which is EUPL-1.2, inherited from <a href="https://github.com/sunbird-tools/sunbird">Sunbird</a>.
</p>

<p align="center">
<sub>Third-party files bundled with an app keep their own licenses: Eidos, for instance, ships OMOD translations under GPL-3.0-only.</sub>
</p>

&nbsp;

<p align="center">
	<img src="https://raw.githubusercontent.com/catppuccin/catppuccin/main/assets/misc/transparent.png" height="60" width="0px"/>
</p>

<p align="center">
	<sub>Built with 🦀 and ❤️</sub>
</p>



# <p align="center">BlurayPlayer Plugin for Enigma2 (E²)</p>

<p align="center">
  <a href="https://github.com/oe-alliance-plugins/BlurayPlayer"><img alt="Repository size" src="https://img.shields.io/github/repo-size/oe-alliance-plugins/BlurayPlayer.svg"></a>
  <a href="https://visitorbadge.io/status?path=https://github.com/oe-alliance-plugins/BlurayPlayer"><img alt="Views" src="https://api.visitorbadge.io/api/visitors?path=https://github.com/oe-alliance-plugins/BlurayPlayer&label=Views&countColor=blue&style=flat"></a>
  <a href="https://visitorbadge.io/status?path=https://github.com/oe-alliance-plugins/BlurayPlayer"><img alt="Visitors today" src="https://api.visitorbadge.io/api/daily?path=https://github.com/oe-alliance-plugins/BlurayPlayer&label=Visitors%20Today&countColor=blue&style=flat"></a>
</p>

---

### 📦 Overview

Plays Blu-ray discs, folders and ISO images on Enigma2 receivers.

**Key features**
- **Sources:** discs in a drive, Blu-ray folders and local ISO images (`.iso`, `.img`, `.nrg`)
- **Titles:** list of the titles with duration and chapters, the main title comes first
- **Movie list:** OK on a Blu-ray folder or ISO image opens the title selection
- **Languages:** preferred language for disc, menu and audio, player region
- **AACS:** optional support for protected discs with your own key database `KEYDB.cfg` in `/media/hdd/aacs/` or `/etc/xdg/aacs/` (off by default, the plugin does not contain or download keys, [information](https://fvonline-db.bplaced.net/)); only on images whose Enigma2 plays Blu-ray discs itself (openATV, OpenSPA)

**Needs:** `libbluray`, `libudfread`, `libaacs` for protected discs

![Title selection](https://cloud.githubusercontent.com/assets/1623947/13556345/f3fc00d2-e3df-11e5-845a-c509fd6ad9da.jpg)

Package: `enigma2-plugin-extensions-blurayplayer`

---

<div align="center">
<table>
  <tr>
    <td><b>🏗️ Build</b></td>
    <td>
      <a href="https://github.com/oe-alliance-plugins/BlurayPlayer/actions/workflows/buildbot.yml"><img alt="Build" src="https://github.com/oe-alliance-plugins/BlurayPlayer/actions/workflows/buildbot.yml/badge.svg"></a>
      <a href="https://github.com/oe-alliance-plugins/BlurayPlayer/actions/workflows/compile.yml"><img alt="Compile" src="https://github.com/oe-alliance-plugins/BlurayPlayer/actions/workflows/compile.yml/badge.svg"></a>
      <br>
      <a href="https://github.com/oe-alliance-plugins/BlurayPlayer/actions/workflows/pylint.yml"><img alt="Lint" src="https://github.com/oe-alliance-plugins/BlurayPlayer/actions/workflows/pylint.yml/badge.svg"></a>
      <a href="https://github.com/oe-alliance-plugins/BlurayPlayer/actions/workflows/ruff.yml"><img alt="Ruff" src="https://github.com/oe-alliance-plugins/BlurayPlayer/actions/workflows/ruff.yml/badge.svg"></a>
      <a href="https://github.com/oe-alliance-plugins/BlurayPlayer/actions/workflows/autotag.yml"><img alt="Autotag" src="https://github.com/oe-alliance-plugins/BlurayPlayer/actions/workflows/autotag.yml/badge.svg"></a>
    </td>
  </tr>
  <tr>
    <td><b>🔍 Code quality</b></td>
    <td>
      <a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_BlurayPlayer"><img alt="Quality Gate" src="https://sonarcloud.io/api/project_badges/measure?project=oe-alliance-plugins_BlurayPlayer&metric=alert_status"></a>
      <a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_BlurayPlayer"><img alt="Reliability" src="https://sonarcloud.io/api/project_badges/measure?project=oe-alliance-plugins_BlurayPlayer&metric=reliability_rating"></a>
      <a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_BlurayPlayer"><img alt="Security" src="https://sonarcloud.io/api/project_badges/measure?project=oe-alliance-plugins_BlurayPlayer&metric=security_rating"></a>
      <a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_BlurayPlayer"><img alt="Maintainability" src="https://sonarcloud.io/api/project_badges/measure?project=oe-alliance-plugins_BlurayPlayer&metric=sqale_rating"></a>
      <br>
      <a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_BlurayPlayer"><img alt="Bugs" src="https://sonarcloud.io/api/project_badges/measure?project=oe-alliance-plugins_BlurayPlayer&metric=bugs"></a>
      <a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_BlurayPlayer"><img alt="Vulnerabilities" src="https://sonarcloud.io/api/project_badges/measure?project=oe-alliance-plugins_BlurayPlayer&metric=vulnerabilities"></a>
      <a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_BlurayPlayer"><img alt="Code smells" src="https://sonarcloud.io/api/project_badges/measure?project=oe-alliance-plugins_BlurayPlayer&metric=code_smells"></a>
      <a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_BlurayPlayer"><img alt="Duplicated lines" src="https://sonarcloud.io/api/project_badges/measure?project=oe-alliance-plugins_BlurayPlayer&metric=duplicated_lines_density"></a>
      <a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_BlurayPlayer"><img alt="Lines of code" src="https://sonarcloud.io/api/project_badges/measure?project=oe-alliance-plugins_BlurayPlayer&metric=ncloc"></a>
    </td>
  </tr>
  <tr>
    <td><b>📦 Releases</b></td>
    <td>
      <a href="https://github.com/oe-alliance-plugins/BlurayPlayer/tags"><img alt="Latest version" src="https://img.shields.io/github/v/tag/oe-alliance-plugins/BlurayPlayer?label=Latest%20version&color=darkviolet"></a>
      <a href="https://github.com/oe-alliance-plugins/BlurayPlayer/releases/latest"><img alt="Release date" src="https://img.shields.io/github/release-date/oe-alliance-plugins/BlurayPlayer?label=From&color=darkviolet"></a>
    </td>
  </tr>
  <tr>
    <td><b>📈 Activity</b></td>
    <td>
      <a href="https://github.com/oe-alliance-plugins/BlurayPlayer/commits"><img alt="Last commit" src="https://img.shields.io/github/last-commit/oe-alliance-plugins/BlurayPlayer"></a>
      <a href="https://github.com/oe-alliance-plugins/BlurayPlayer/commits"><img alt="Commits per year" src="https://img.shields.io/github/commit-activity/y/oe-alliance-plugins/BlurayPlayer.svg?label=commits%2Fyear"></a>
      <a href="https://github.com/oe-alliance-plugins/BlurayPlayer/commits"><img alt="Commits per month" src="https://img.shields.io/github/commit-activity/m/oe-alliance-plugins/BlurayPlayer.svg?label=commits%2Fmonth"></a>
      <a href="https://github.com/oe-alliance-plugins/BlurayPlayer/graphs/contributors"><img alt="Contributors" src="https://img.shields.io/github/contributors/oe-alliance-plugins/BlurayPlayer?style=flat"></a>
    </td>
  </tr>
  <tr>
    <td><b>🤝 Community</b></td>
    <td>
      <a href="https://github.com/oe-alliance-plugins/BlurayPlayer/stargazers"><img alt="Stars" src="https://img.shields.io/github/stars/oe-alliance-plugins/BlurayPlayer?style=flat"></a>
      <a href="https://github.com/oe-alliance-plugins/BlurayPlayer/forks"><img alt="Forks" src="https://img.shields.io/github/forks/oe-alliance-plugins/BlurayPlayer?style=flat"></a>
      <a href="https://github.com/oe-alliance-plugins/BlurayPlayer/issues"><img alt="Issues" src="https://img.shields.io/github/issues/oe-alliance-plugins/BlurayPlayer?color=blue&style=flat"></a>
      <a href="https://github.com/oe-alliance-plugins/BlurayPlayer/pulls"><img alt="Pull requests welcome" src="https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat"></a>
    </td>
  </tr>
  <tr>
    <td><b>🧾 Project</b></td>
    <td>
      <a href="LICENSE.txt"><img alt="License GPLv2" src="https://img.shields.io/badge/License-GPLv2-blue.svg"></a>
      <img alt="Platform Enigma2" src="https://img.shields.io/badge/Platform-Enigma2-orange.svg">
      <a href="https://python.org"><img alt="Python 3" src="https://img.shields.io/badge/Python-3.x-darkviolet.svg?style=flat"></a>
    </td>
  </tr>
</table>
<a href="https://sonarcloud.io/summary/new_code?id=oe-alliance-plugins_BlurayPlayer"><img alt="SonarQube Cloud" src="https://sonarcloud.io/images/project_badges/sonarcloud-light.svg"></a>
</div>

---

### 📜 License Information [![License: GPL v2](https://img.shields.io/badge/License-GPLv2-blue.svg)](https://www.gnu.org/licenses/old-licenses/gpl-2.0)

This is free software; you can redistribute it and/or modify it under the terms of the GNU General Public License as published by the Free Software Foundation

This plugin is released under GPLv2. See [LICENSE](https://www.gnu.org/licenses/old-licenses/gpl-2.0.html) for full details.

---

### 🙏 Credits

**🧑‍💻 Author**
- Original idea and created by **Taapat** ([original repository](https://github.com/Taapat/enigma2-plugin-blurayplayer))

**Special thanks**
- All contributors and testers
- Open source community
- Enigma2 developers

---

### 🤝 Contributing & Contact

BlurayPlayer is created by users for users and we welcome every contribution. There are no highly paid developers. There are only users who have seen a problem and done their best to fix it. This means BlurayPlayer will always need the contributions of users like you. How can you get involved?

For questions or feedback, feel free and please open an issue or contribute with a Pull Request!

Pull requests are very welcome for:
- **Coding:** Developers can help by fixing a bug, adding new features, Integration improvements, Feature enhancements
- **Localization:** Translate into your native language.
- **Helping users:** Our support process relies on enthusiastic contributors like you to help others.

Your contribution is very welcome! Follow these steps:

1. 🍴 Fork this repository
2. 🔄 Create a branch for your feature
3. 💻 Make your changes
4. ✅ Commit using conventional messages
5. 📤 Push to your branch
6. 🔍 Open a Pull Request

Enjoy and help us improve it today. :)

### 🚨 Disclaimer

The project author is not responsible for how this software is used by others. It is not intended to be used for accessing or distributing copyrighted materials without authorization.
Users are solely responsible for determining the legality of their actions.

This repository has no control over the streams, links, or the legality of the content provided by the different hosts (including all mirror sites). It is the end user's responsibility to ensure the legal use of these streams, and we strongly recommend verifying that the content complies with all applicable laws, including copyright laws and regulations of your country's jurisdiction before use.

---

### 🤝 Contributing Details

For detailed contributing guidelines including testing procedures and AI policy, please see [CONTRIBUTING.md](https://github.com/oe-alliance-plugins/.github/blob/main/docs/CONTRIBUTING.md).

---

⭐️ If you find this plugin useful, please give it a star on GitHub!
Thanks! ❤️ 💞 💖 ❤️‍🔥 💗

# PythonASCIINewYearFireworksTerminal

**Web version:** https://newyearfireworks-three.sudarshantechlabs.com

**Project page:** https://newyearfireworks-py.sudarshantechlabs.com

![License: MIT](https://img.shields.io/badge/license-MIT-green) ![Python 3](https://img.shields.io/badge/python-3-blue) ![Terminal](https://img.shields.io/badge/platform-terminal-black)

> New Year's night fireworks drawn in coloured ASCII letters in your terminal. Shells rise over a city river and burst into peonies, willows, rings and crackling stars.

PythonASCIINewYearFireworksTerminal is the terminal twin of [ThreeJSASCIINewYearFireworks](https://github.com/SUDARSHANCHAUDHARI/ThreeJSASCIINewYearFireworks). Fireworks launch on their own over a night skyline, burst in several classic shapes and glow in the river below.

## Screenshots

![PythonASCIINewYearFireworksTerminal screenshot 1](screenshots/screenshot-1.jpg)
![PythonASCIINewYearFireworksTerminal screenshot 2](screenshots/screenshot-2.jpg)
![PythonASCIINewYearFireworksTerminal screenshot 3](screenshots/screenshot-3.jpg)
![PythonASCIINewYearFireworksTerminal screenshot 4](screenshots/screenshot-4.jpg)

## Overview

One Python file, standard library only. Each frame is drawn with 24-bit ANSI colour, one letter per terminal cell, picked by brightness from the same 17-step ramp as the three.js version.

## Features

- Shells rise with a fading trail and burst as peony, willow, ring or crackle.
- Sparks fall under gravity, slow down in the air and fade, and the bursts reflect in the river.
- A finale mode fires a full-sky barrage.

## Usage

```sh
git clone https://github.com/SUDARSHANCHAUDHARI/PythonASCIINewYearFireworksTerminal.git
cd PythonASCIINewYearFireworksTerminal
python3 fireworks.py
python3 fireworks.py --finale   # start with the finale
python3 fireworks.py --frame    # run the show 4 seconds, print one plain-text frame and exit
python3 fireworks.py --version
```

`--t N` sets how many seconds `--frame` runs before it prints (default 4, at most 60).

## Keys

- `F` finale
- `Space` pause
- `Q`, `Esc` or `Ctrl-C` quit

Arrow keys and other keys do nothing. Resize the window any time; the picture follows.

## Requirements

- Python 3.9 or newer (tested on 3.9, 3.11 and 3.15), standard library only. Nothing to install.
- A real terminal on stdin and stdout. Piped or redirected output stops with an error; use `--frame` for that.
- A terminal with truecolor (24-bit) support, such as iTerm2, Kitty, WezTerm or Windows Terminal. The default macOS Terminal.app has no truecolor, so the colours look wrong there.

## Exit codes

- `0` quit with `Q`, `Esc` or `Ctrl-C`, or `--frame` printed
- `2` bad arguments, or not running in a terminal
- `143` / `129` stopped by `SIGTERM` / `SIGHUP`. The terminal is put back first.

## Tests

```sh
python3 -m unittest -v
```

They check the show against numbers from the web page's simulation, key handling and real pseudo-terminal runs. No network needed.

## License

MIT © 2026 Sudarshan Kishor Chaudhari (SudarshanTechLabs) — see [LICENSE](LICENSE).

---

## About

I'm Sudarshan Kishor Chaudhari, a Senior Quality Engineer, Test Automation specialist, and AI systems builder based in Bangkok, Thailand.

I have 13+ years of experience in software quality engineering, working across SaaS, fintech, gaming, web, mobile, cloud, and digital signage platforms. My background combines hands-on test automation with QA leadership, test strategy, CI/CD, release quality, production investigation, and cross-platform validation.

Alongside my professional QA career, I run [SudarshanTechLabs](https://sudarshantechlabs.com/), my independent engineering and product lab where I design, build, test, and ship software across Android, web, AI, cybersecurity, developer tooling, and cross-platform applications.

### What I work on

- ⚙️ **Quality Engineering & Test Automation** — Playwright, Selenium, Cypress, Appium, API testing, automation frameworks, end-to-end testing, CI/CD, release gates, GitHub Actions, risk-based testing, and production validation
- 🤖 **AI Systems & Automation** — AI agents, multi-agent orchestration, MCP servers, AI-assisted QA, prompt tooling, developer workflows, automation systems, and Claude Code plugins
- 📱 **Mobile & Cross-Platform Applications** — Android applications built with Kotlin and Jetpack Compose, Google Play releases, automated build and publishing pipelines, and cross-platform development spanning iOS, web, Windows, and macOS
- 🌐 **Web Applications & Platforms** — Full-stack applications using Next.js, TypeScript, Firebase, Cloudflare, REST APIs, and modern web infrastructure
- 🛠️ **Developer Tooling & CLI Engineering** — Rust, Python, TypeScript, CLI utilities, multi-repository tooling, build automation, release tooling, and engineering productivity systems
- 🛡️ **Cybersecurity & Observability** — Threat detection, log analysis, security auditing, vulnerability assessment, monitoring, and security-focused developer tools
- 📺 **Digital Signage & Device Platforms** — Content validation, playback testing, device compatibility, production investigation, monitoring, and QA across diverse hardware and operating-system environments

My work sits at the intersection of quality engineering, automation, AI, and software development. I approach products with a QA mindset from the beginning: understanding failure modes, designing for testability, automating repetitive work, and building release confidence into the engineering process.

Through SudarshanTechLabs, I also build products and tools from idea to production, covering architecture, development, testing, CI/CD, release automation, monitoring, and ongoing maintenance.

🌐 [sudarshantechlabs.com](https://sudarshantechlabs.com/) · 💼 [LinkedIn](https://linkedin.com/in/sudarshan-chaudhari) · 🐙 [GitHub](https://github.com/SUDARSHANCHAUDHARI) · ✉️ [sunny.sudarshan@gmail.com](mailto:sunny.sudarshan@gmail.com)

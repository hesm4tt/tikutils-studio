# TikUtils Studio

<p align="center"><strong>A glass-inspired desktop workspace for TikUtils.</strong><br>Patch videos, inspect public video metadata, and download available streams from one desktop app.</p>

<p align="center"><a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-69e5e0?style=for-the-badge"></a> <img alt="Platform: Windows and macOS (Apple Silicon)" src="https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20(Apple%20Silicon)-ff4b70?style=for-the-badge"> <img alt="Python 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-252b3b?style=for-the-badge"></p>

![TikUtils Studio patch screen](assets/screenshot.png)

> [!WARNING]
> Patching is experimental. It modifies MP4 structure and may affect compatibility. In testing, FFmpeg could not decode the audio in a patched sample. **Always check playback and audio before uploading.** TikTok can change its processing at any time; passthrough and quality are not guaranteed.

## At a glance

- **Patch video** — opens first; copies and patches MP4s or encodes other formats using FFmpeg and your selected H.264/H.265 and CRF settings.
- **Analyze** — retrieves public metadata, basic statistics, and available streams using the upstream analyzer.
- **Download** — save a selected stream with progress reporting when TikTok exposes one.
- **Windows interface** — custom traffic-light controls, translucent panels, and Windows acrylic where supported.

TikTok access and available information depend on the service, region, and video. Private or restricted videos may not work. Only download material you have permission to use.

## Getting started

### Run from source

Requirements: Windows 10/11, Python 3.10+, and FFmpeg available as `ffmpeg` on your PATH for encoding non-MP4 files. FFmpeg builds used for H.264/H.265 must support `libx264` and `libx265`. No account or API key is needed for this app.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python fetch_backend.py
python app.py
```

The current source uses built-in patcher defaults rather than fetching the upstream remote configuration. The optional acrylic effect depends on Windows graphics and transparency settings; the app remains usable without it.

### Build the Windows app

```powershell
python -m pip install -r requirements-build.txt
.\build.ps1
```

The build is written to `dist/TikUtils-Studio/`. This build does **not** bundle FFmpeg; install it separately and put it on PATH. The `--onedir` layout leaves Qt libraries accessible rather than packing them into a single executable. Review [third-party notices](THIRD_PARTY_NOTICES.md) and the obligations of the exact dependencies you redistribute before publishing a binary release.

## How to use

1. Open **Patch video** and select a source file.
2. If the input is not MP4, choose a codec and CRF. MP4 files take the upstream copy-and-patch path.
3. Choose an output location. The app stages work in a temporary folder and leaves the source untouched.
4. Verify that the resulting video and audio play correctly before uploading.

For analysis, select **Analyze & download**, paste a public TikTok URL, and select **Analyze video**. If streams are available, select one and choose **Download stream**.

## How it works

The setup script downloads pinned, SHA-256-verified copies of the public-page analyzer from [TikUtils](https://git.buwryy.net/buwryy/tikutils) and the patching core from [tiktok-lossless-upload](https://git.buwryy.net/buwryy/tiktok-lossless-upload). The default upstream `obx` method modifies an MP4's audio tail and metadata; it does not re-encode MP4 video. For non-MP4 input, FFmpeg encodes before patching. These techniques are experimental, not a promise that a platform will retain the original quality.

## Troubleshooting

| Problem | What to check |
| --- | --- |
| Encoding fails | Confirm `ffmpeg -version` works in PowerShell and that your build includes the selected encoder. |
| Patching fails | Try a non-fragmented MP4 containing a video track and AAC audio. |
| Output has no audio | Test in another player and keep the original file. The method can produce files some decoders cannot play correctly. |
| Analysis returns an error or no streams | Confirm the video is public; service changes and regional restrictions can affect access. |
| Glass effect is missing | Enable transparency effects in Windows; support varies by graphics environment. |

## Project layout

```text
app.py                    Windows interface and application workflows
fetch_backend.py          Fetches the pinned upstream backend files
assets/screenshot.png     Application screenshot
docs/                     Static GitHub Pages site
licenses/                 Upstream MIT license notices
```

## Credits and licensing

TikUtils Studio is an independent frontend based on **[TikUtils by buwryme](https://git.buwryy.net/buwryy/tikutils)** and **[tiktok-lossless-upload by miles](https://git.buwryy.net/buwryy/tiktok-lossless-upload)**. Both upstream projects are MIT licensed; their copyright notices are preserved in [licenses](licenses/). Upstream credits Editing News' patcher as the inspiration for the reverse engineering.

See [LICENSE](LICENSE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for more details. TikUtils Studio is not affiliated with TikTok or ByteDance.

## Contributing

Issues and pull requests are welcome. When reporting a bug, include Windows version, how you ran the app, steps to reproduce, and the error message. Avoid sharing private video URLs or personal data. Preserve the upstream notices when modifying or redistributing the upstream files.

## GitHub Pages

The static site is in [`docs/`](docs/). In your GitHub repository, open **Settings → Pages**, choose **Deploy from a branch**, select your publishing branch and the `/docs` folder, then save. The site uses relative paths and works for project sites without a custom domain. Add release links after you create a GitHub release.

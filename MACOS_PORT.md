# macOS port handoff: TikUtils Studio

This is a plan for implementing and testing a native macOS build of this repository. It is not a macOS app or a tested build. Work from a macOS machine and keep the existing Windows release working.

## Goal

Port the PySide6 frontend to macOS. Preserve the translucent, layered glass style and start on Patch Video. Unlike the customary macOS title bar, use **Windows-style square minimize, maximize/restore, and close controls on the right**. Keep the existing analyzer, downloader, patcher, upstream credits, and licensing notices.

## Setup

1. Install a current supported Python 3.10+ and an FFmpeg build with libx264/libx265 available on PATH. For local development, Homebrew's Python and FFmpeg are reasonable options.
2. Clone this repository, create a virtual environment, and run:

   ```sh
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements-build.txt
   python fetch_backend.py
   python app.py
   ```

3. Confirm the fetched files pass their SHA-256 checks. Do not commit `analyzer.py` or `patcher_core.py`; the repository intentionally fetches pinned upstream copies.

## Implementation

1. Inspect `GlassApp` in `app.py`. Replace or branch the existing traffic-light controls by platform: on macOS render three accessible rectangular right-aligned buttons (−, maximize/restore, ×), without changing the current Windows layout. Wire them to `showMinimized`, `showMaximized`/`showNormal`, and `close`. Add tooltips, keyboard focus and accessible names. Ensure title-bar dragging, double-click behavior, resize grip, minimization, restoring from the Dock, and fullscreen/maximize work.
2. Replace the Windows-only `SetWindowCompositionAttribute` acrylic call on macOS with a native `NSVisualEffectView` backdrop through a suitable supported PySide6/PyObjC bridge, or another documented native integration. Keep translucent panels above the backdrop; use appropriate blending/material settings and preserve contrast. Handle macOS Reduce Transparency with an opaque readable fallback. The existing Windows acrylic code should only run on Windows. Validate the blur visually against a moving or patterned desktop background; gradients alone do not count as blur.
3. Check the frameless window, rounded corners, focus behavior, high-DPI scaling, dark/light appearance, native file dialogs and quit shortcuts. Keep file controls and layouts usable at the minimum size.
4. Resolve FFmpeg on macOS without assuming that a Finder-launched app inherits a shell PATH. Prefer an explicit user-configurable binary location or a documented discovery strategy for Apple Silicon and Intel Homebrew locations. Clearly report a missing executable. Do not silently bundle FFmpeg without reviewing the exact binary's license and source obligations.
5. Preserve the About & Credits dialog, MIT notices for both upstream projects, and the third-party notices. Document any additional Qt/PyObjC or native library license obligations.
6. Add a macOS-specific PyInstaller build script producing a `.app` bundle; add any required resources and a bundle identifier. Document architecture, minimum macOS, dependencies, and a separate release artifact. Test on each architecture claimed. For public distribution, document signing, hardened runtime, and notarization requirements; do not claim an unsigned/unnotarized build is notarized.

## Validation checklist

- Launch from Finder and Terminal on supported macOS versions; verify the app opens on Patch Video.
- Confirm minimize, maximize/restore, close, dragging, resizing, Dock restore, keyboard access and screen-reader labels.
- Verify real backdrop blur on a patterned desktop and the Reduce Transparency fallback.
- Process a sample MP4 and a non-MP4, verify progress/errors and that the input remains unchanged; check both output audio and video. The existing patch method may produce audio some players cannot decode, and upload passthrough is not guaranteed.
- Exercise analysis and stream download with a public URL; report if TikTok blocks access. Test offline and missing-FFmpeg errors.
- Build the `.app` on macOS, run it on a clean machine, and review all redistributed dependency licenses before attaching it to a release.

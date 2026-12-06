# Third-party notices

## TikUtils

The public-video analyzer derives from TikUtils, Copyright (c) 2026 buwryme, MIT License. Source: https://git.buwryy.net/buwryy/tikutils . See `licenses/tikutils-MIT.txt`.

## tiktok-lossless-upload

The patcher core derives from tiktok-lossless-upload, Copyright (c) 2026 miles, MIT License. Source: https://git.buwryy.net/buwryy/tiktok-lossless-upload . See `licenses/tiktok-lossless-upload-MIT.txt`. The upstream project credits reverse engineering from Editing News' patcher.

## Qt for Python (PySide6), Qt, and Shiboken

The frontend depends on Qt for Python and Qt. The installed PySide6 Essentials 6.12.1 package lists LGPL-3.0-only OR GPL-2.0-only OR GPL-3.0-only; Qt includes components under their respective licenses. See https://doc.qt.io/qtforpython-6/licenses.html and https://www.qt.io/licensing/open-source-lgpl-obligations for license terms, notices, source and redistribution requirements. PySide source: https://code.qt.io/cgit/pyside/pyside-setup.git/ . Review the actual components and versions included in each distribution.

## FFmpeg

FFmpeg is a separate external dependency and is not included in the build recipe in this repository. FFmpeg is developed by the FFmpeg project: https://ffmpeg.org/ . The license of a binary depends on its configuration; obtain the source, notices and license terms from the distributor of the exact build you choose. The earlier local prototype included a GPL-enabled build from gyan.dev; do not assume that prototype is prepared for redistribution.

## PyInstaller

The optional build tool PyInstaller is GPL-2.0-or-later with a bootloader exception. See https://pyinstaller.org/en/stable/license.html . Review its license and the licenses of all collected components when distributing builds.

TikTok is a trademark of its respective owner. This project is not affiliated with TikTok or ByteDance.

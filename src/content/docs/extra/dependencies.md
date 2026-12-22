---
title: Dependencies and Acknowledgements
description: "The libraries, tools, font and icons that GpgFrontend is built with, and where to find each project."
sidebar:
  label: Dependencies
  order: 2
---

## Libraries

GpgFrontend uses the libraries and tools below. Each has its own license. For
details, or to get the source code, visit the homepage of each project. To see
what your computer needs to run the app, see
[System Requirements](/appendix/system-requirement/).

Some changes over time are worth knowing:

- Since v2.1.9, GpgFrontend no longer uses the QtAES library. The app's own
  internal cryptography (not your OpenPGP messages) moved to OpenSSL, with
  AES-GCM as the only mode.
- Since v2.2.0, this internal cryptography uses **libsodium** instead of
  OpenSSL. Its main use is to encrypt the app's own saved data
  (XChaCha20-Poly1305). It also covers hashing, HMAC, random numbers,
  password hashing and key derivation. OpenSSL is still used by the email
  module, for its secure (TLS) connections to mail servers. Qt may also use
  it for other secure connections.
- Since v2.2.5, the update check also uses **libsodium**. It checks the
  signature on the list of releases that the app downloads, so a fake list
  is refused. See [How Releases and Updates Work](/appendix/release-updates/).

### Common

- **Qt (Open Source)**: [https://www.qt.io][qt]
- **Qt Translations** (`qttranslations`):
  [https://github.com/qt/qttranslations][qttranslations]. Translates Qt's own
  standard texts, such as the buttons of system dialogs, into your language.
- **GnuPG**: [https://gnupg.org][gnupg]
- **GpgME**: [https://gnupg.org/software/gpgme/index.html][gnupg-gpgme]
- **libgpg-error** and **libassuan**: [https://gnupg.org][gnupg]. Helper
  libraries of GnuPG that GpgME needs.
- **rPGP** (the `pgp` crate, Rust): [https://github.com/rpgp/rpgp][rpgp]. The
  second OpenPGP engine.
- **Corrosion**: [https://github.com/corrosion-rs/corrosion][corrosion]. Builds
  the Rust part of GpgFrontend.
- **OpenSSL**: [https://openssl-library.org][openssl-library]
- **libarchive**: [https://www.libarchive.org][libarchive]
- **libsodium**: [https://libsodium.gitbook.io/doc][libsodium]
- **Lua** 5.4.7 (MIT License): [https://www.lua.org][lua]. Built into
  GpgFrontend to run the scripts that place module menus, buttons and
  settings pages.
- **VMime** (GPL-3.0): [https://www.vmime.org][vmime]. Used by the email
  module to read, build and send email messages.
- **Tiptap** (MIT): [https://tiptap.dev][tiptap]. The editor for encrypted
  notes.
- **Marked** (MIT): [https://marked.js.org][marked]. Reads the Markdown of a
  note.

### Windows

- **MSYS2**: [https://www.msys2.org][msys2]
- **mingw-w64**: [https://www.mingw-w64.org][mingw-w64]
- **Microsoft Edge WebView2**: [https://developer.microsoft.com/microsoft-edge/webview2/][webview2].
  Shows HTML email formatted, and the note editor.

### Linux

- **AppImage**: [https://appimage.org][appimage]
- **libsecret**: [https://gitlab.gnome.org/GNOME/libsecret][gnome-gitlab-libsecret]

### macOS

- **macOS Application Bundles**: [About Bundles (Apple)][apple-aboutbundles]
- **Xcode Command Line Tools**: [https://developer.apple.com/xcode/][apple-xcode]
- **WebKit**: part of macOS. Shows HTML email formatted, and the note editor.

### Optional

- **Qt WebEngine**: [https://doc.qt.io/qt-6/qtwebengine-index.html][qt-webengine].
  Used only by the optional WebEngine module, which shows HTML email formatted,
  and the note editor, on Linux. The official downloads leave it out.

## Fonts

GpgFrontend includes the **JetBrains Mono NL** 2.304 font, from the
[JetBrains Mono][jetbrains-mono] project. It is the default font of the text
editor and the Status Panel. The font is licensed under the SIL Open Font
License 1.1 (OFL-1.1), and the font files are included unchanged.

## Icons

The icons in this software come from [Alibaba Iconfont][iconfont], a vector
icon library.

[qt]: https://www.qt.io
[qttranslations]: https://github.com/qt/qttranslations
[gnupg]: https://gnupg.org
[gnupg-gpgme]: https://gnupg.org/software/gpgme/index.html
[openssl-library]: https://openssl-library.org
[libarchive]: https://www.libarchive.org
[libsodium]: https://libsodium.gitbook.io/doc
[msys2]: https://www.msys2.org
[mingw-w64]: https://www.mingw-w64.org
[appimage]: https://appimage.org
[gnome-gitlab-libsecret]: https://gitlab.gnome.org/GNOME/libsecret
[apple-aboutbundles]: https://developer.apple.com/library/archive/documentation/CoreFoundation/Conceptual/CFBundles/AboutBundles/AboutBundles.html
[apple-xcode]: https://developer.apple.com/xcode/
[iconfont]: https://www.iconfont.cn/
[lua]: https://www.lua.org
[tiptap]: https://tiptap.dev
[marked]: https://marked.js.org
[vmime]: https://www.vmime.org
[jetbrains-mono]: https://github.com/JetBrains/JetBrainsMono
[rpgp]: https://github.com/rpgp/rpgp
[corrosion]: https://github.com/corrosion-rs/corrosion
[webview2]: https://developer.microsoft.com/microsoft-edge/webview2/
[qt-webengine]: https://doc.qt.io/qt-6/qtwebengine-index.html

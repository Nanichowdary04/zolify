# Zolify

A one-click rebrand of a [Morphe](https://morphe.software)-patched YouTube Music app into **Zolify**: its own name, icon,
landing page ("Developed by Nani") and header logo. It also removes the Morphe start-up animation, so the
landing page goes straight into the music.

> This repo contains **only my code and build script**. It does not include or distribute YouTube Music or any
> APK. You patch your own copy, the same way ReVanced/Morphe work.

**Status: in development.** The rebrand and one-click install work. In progress: remote config, so the
landing page texts load from a Supabase table (`supabase/schema.sql`) and can be edited from `admin/index.html`.
Until that backend is live, the app uses its built-in texts.

## Screenshots

| Landing page | App |
|---|---|
| <img src="screenshots/landing.png" width="270" alt="Zolify landing page: logo, Zolify, RIDE THE WAVE, Developed by Nani"> | <img src="screenshots/app.png" width="270" alt="Zolify home screen with the Zolify logo in the header"> |

## What it does

| Before | After |
|---|---|
| "YT Music" icon and label | Zolify icon (orange play + sound waves) and label |
| Opens straight into the app | 1.8 s landing page: logo, *Zolify*, *RIDE THE WAVE*, *Developed by Nani* |
| 2 s Morphe "M" animation | Skipped |
| "Music" logo in the app header | Zolify wordmark |
| Separate Google sign-in | Signs in automatically with the phone's Google account through GmsCore (microG) |

## One-click install

**Download:** [Zolify-installer (latest release)](https://github.com/Nanichowdary04/zolify/releases/latest)

Requirements on the PC: Java 17+, Python 3 with Pillow (`pip install pillow`), and the Android SDK
(Android Studio installs it). On the phone: USB debugging on.

1. Download the installer zip above and unzip it.
2. Get a Morphe-patched YouTube Music APK: install the [Morphe](https://morphe.software) manager, patch
   YouTube Music with it, and export the patched APK. Put it in `input\`.
3. If the phone doesn't have GmsCore (microG) yet, download `GmsCore.apk` from Morphe's site and put it in `input\` too.
4. On the phone: Settings > About phone > Software information > tap **Build number** 7 times, then turn on
   **USB debugging** in Developer options.
5. Plug in the phone (allow the USB debugging prompt) and double-click **`install.bat`**.

Zolify appears on your home screen a couple of minutes later.

It builds `Zolify.apk`, installs GmsCore if missing, then installs Zolify. With no phone connected it only
builds the APK, which you can copy over and open on the phone.

You can change the texts: `install.bat -Name Zolify -Tagline "RIDE THE WAVE" -Dev Nani`

## How it works

```
your APK -> apktool decode -> rebrand.py -> compile landing page (javac + d8) -> apktool build -> zipalign + sign -> adb install
```

- **`rebrand.py`** edits the decoded app:
  - **Manifest:** every Morphe launcher alias (`.morphe_*`) now points at the landing page and uses the new icon and name. A `Splash` activity is added.
  - **Resources:** adds the logo vector and adaptive icon, replaces Morphe's "M" icons, redraws the header wordmark at each screen density, and blanks the start-up Lottie animation.
  - **Cleanup:** removes the `values-mcc1xxx` folders that aapt2 refuses to build.
- **`src/Splash.java`** is the landing page. After 1.8 s it opens the music screen, then removes itself from Recents.
- **`install.ps1`** runs the whole pipeline, with each step failing loudly. It signs with the Android debug key, so later rebuilds update in place and you stay signed in.

## Updating

Pull the latest version of this repo and run `install.bat` again. It installs over the old copy and keeps your login.

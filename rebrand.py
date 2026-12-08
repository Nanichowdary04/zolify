"""Rebrand a decoded (apktool d -s) Morphe YouTube Music APK in place.

Usage: python rebrand.py <decoded_dir> [--name Wavora] [--tagline "RIDE THE WAVE"] [--dev Nani]
                         [--sb-url https://x.supabase.co --sb-key <publishable key>]
Writes the landing page source to <decoded_dir>/../Splash.java for install.ps1 to compile.
"""
import argparse, glob, os, re, shutil
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("dir"); ap.add_argument("--name", default="Wavora")
ap.add_argument("--tagline", default="RIDE THE WAVE"); ap.add_argument("--dev", default="Nani")
ap.add_argument("--sb-url", default=""); ap.add_argument("--sb-key", default="")
a = ap.parse_args()
D, RES = a.dir, os.path.join(a.dir, "res")
HERE = os.path.dirname(os.path.abspath(__file__))
SPLASH = "com.nani.wavora.Splash"
MUSIC = "com.google.android.apps.youtube.music.activities.MusicActivity"
ORANGE, DARK = "#FF4D2E", (14, 14, 16, 255)

def rd(p): return open(p, encoding="utf-8").read()
def wr(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8", newline="\n").write(s)

LOGO = """<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">
    <path android:fillColor="#FFFF4D2E" android:pathData="M46,32a22,22 0 1,1 0,44a22,22 0 1,1 0,-44z" />
    <path android:fillColor="#FFFFFFFF" android:pathData="M40,43L57,54L40,65z" />
    <path android:strokeColor="#FFFFFFFF" android:strokeWidth="4" android:strokeLineCap="round" android:pathData="M74,45a12,12 0 0,1 0,18" />
    <path android:strokeColor="#FFFF4D2E" android:strokeWidth="4" android:strokeLineCap="round" android:pathData="M81,41a18,18 0 0,1 0,26" />
</vector>
"""
BG = '<?xml version="1.0" encoding="utf-8"?>\n<shape xmlns:android="http://schemas.android.com/apk/res/android"><solid android:color="#FF0E0E10"/></shape>\n'
ICON = """<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@drawable/brand_bg" />
    <foreground android:drawable="@drawable/brand_fg" />
</adaptive-icon>
"""

# 1. aapt2 rejects the mcc1xxx resource folders apktool decodes; they are unused regional overrides.
for d in glob.glob(os.path.join(RES, "*mcc1[0-9][0-9][0-9]*")):
    shutil.rmtree(d)

# 2. Logo, background and launcher icon.
wr(os.path.join(RES, "drawable", "brand_fg.xml"), LOGO)
wr(os.path.join(RES, "drawable", "brand_bg.xml"), BG)
wr(os.path.join(RES, "mipmap-anydpi-v26", "brand_launcher.xml"), ICON)

# 3. Manifest: app name/icon, landing activity, every Morphe launcher alias opens the landing page.
mp = os.path.join(D, "AndroidManifest.xml"); m = rd(mp)
m = re.sub(r'(<application [^>]*?)android:icon="[^"]*"', r'\1android:icon="@mipmap/brand_launcher"', m, 1)
m = re.sub(r'(<application [^>]*?)android:label="[^"]*"', r'\1android:label="%s"' % a.name, m, 1)
if SPLASH not in m:
    m = re.sub(r"(<application [^>]*>)", r'\1\n        <activity android:name="%s" android:exported="true" '
               r'android:excludeFromRecents="true" android:noHistory="true" '
               r'android:theme="@android:style/Theme.Material.NoActionBar.Fullscreen"/>' % SPLASH, m, 1)
def alias(t):
    t = re.sub(r'android:icon="[^"]*"', 'android:icon="@mipmap/brand_launcher"', t)
    t = re.sub(r'android:label="[^"]*"', 'android:label="%s"' % a.name, t)
    return t.replace('android:targetActivity="%s"' % MUSIC, 'android:targetActivity="%s"' % SPLASH)
m, aliases = re.subn(r'<activity-alias [^>]*android:name="\.morphe_[^"]*"[^>]*>', lambda x: alias(x.group(0)), m)
assert aliases > 0, "no .morphe_* launcher aliases found - is this a Morphe-patched YT Music APK?"
wr(mp, m)

# 4. Name used in recents and system screens.
sp = os.path.join(RES, "values", "strings.xml"); s = rd(sp)
for key in ("app_launcher_name", "app_name"):
    s = re.sub(r'(<string name="%s">)[^<]*(</string>)' % key, r"\g<1>%s\g<2>" % a.name, s)
wr(sp, s)

# 5. Morphe's own "M" icons (shown by its in-app icon picker and start-up) -> our logo.
for f in glob.glob(os.path.join(RES, "mipmap-anydpi", "morphe_launcher_*.xml")): wr(f, ICON)
for f in glob.glob(os.path.join(RES, "drawable", "morphe_adaptive_foreground_*.xml")): wr(f, LOGO)
for f in glob.glob(os.path.join(RES, "drawable", "morphe_adaptive_background_*.xml")): wr(f, BG)
for f in glob.glob(os.path.join(RES, "drawable", "$morphe_adaptive_foreground_*__0.xml")): os.remove(f)
pp = os.path.join(RES, "values", "public.xml")
wr(pp, re.sub(r'.*name="\$morphe_adaptive_foreground_[a-z_]*__0".*\n', "", rd(pp)))

def logo_png(size):
    S = size * 4; k = S / 108
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    g.ellipse([24 * k, 32 * k, 68 * k, 76 * k], fill=ORANGE)
    g.polygon([(40 * k, 43 * k), (57 * k, 54 * k), (40 * k, 65 * k)], fill="white")
    g.arc([38 * k, 42 * k, 86 * k, 66 * k], -48, 48, fill="white", width=int(4 * k))
    g.arc([46.5 * k, 36 * k, 83 * k, 72 * k], -46, 46, fill=ORANGE, width=int(4 * k))
    return im.resize((size, size), Image.LANCZOS)

DENS = {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}
for d, sc in DENS.items():
    folder = os.path.join(RES, "mipmap-" + d)
    if os.path.exists(os.path.join(folder, "morphe_adaptive_foreground_custom.png")):
        logo_png(round(108 * sc)).save(os.path.join(folder, "morphe_adaptive_foreground_custom.png"))
        Image.new("RGBA", (round(108 * sc),) * 2, DARK).save(os.path.join(folder, "morphe_adaptive_background_custom.png"))

# 6. Header wordmark inside the app (replaces the "Music" logo), same pixel sizes as the originals.
def font(px):
    for f in ("C:/Windows/Fonts/bahnschrift.ttf", "C:/Windows/Fonts/arialbd.ttf"):
        if os.path.exists(f):
            ft = ImageFont.truetype(f, px)
            try: ft.set_variation_by_name("Bold")
            except Exception: pass
            return ft
    return ImageFont.load_default()
for d, sc in DENS.items():
    W, H, k = round(77 * sc), round(26 * sc), 4
    im = Image.new("RGBA", (W * k, H * k), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    h = H * k; r = h * 0.40; c = h / 2; t = r * 0.5
    g.ellipse([c - r, c - r, c + r, c + r], fill=ORANGE)
    g.polygon([(c - t * 0.7, c - t), (c + t, c), (c - t * 0.7, c + t)], fill="white")
    f = font(int(h * 0.62)); x = c + r + h * 0.12
    while x + g.textlength(a.name, font=f) > W * k and f.size > 8: f = font(f.size - 4)
    bb = g.textbbox((0, 0), a.name, font=f)
    g.text((x, (h - (bb[3] - bb[1])) / 2 - bb[1]), a.name, font=f, fill="white")
    out = im.resize((W, H), Image.LANCZOS)
    for n in ("action_bar_logo_ringo2.png", "ytm_logo_ringo2.png"):
        p = os.path.join(RES, "drawable-" + d, n)
        if os.path.exists(p): out.save(p)

# 7. Skip the 2-second "M" start-up animation: replace it with an empty 1-frame one.
BLANK = '{"v":"5.12.1","fr":60,"ip":0,"op":1,"w":432,"h":432,"nm":"blank","ddd":0,"assets":[],"layers":[]}'
for n in ("morphe_startup_animation.json", "morphe_startup_animation_play.json", "app_launch.json"):
    p = os.path.join(RES, "raw", n)
    if os.path.exists(p): wr(p, BLANK)

# 8. Landing page source with the chosen texts.
src = rd(os.path.join(HERE, "src", "Splash.java"))
for k, v in (("NAME", a.name), ("TAGLINE", a.tagline), ("DEV", a.dev), ("SB_URL", a.sb_url.rstrip("/")), ("SB_KEY", a.sb_key)):
    src = src.replace("{{%s}}" % k, v.replace("\\", "\\\\").replace('"', '\\"'))
wr(os.path.join(os.path.dirname(os.path.abspath(D)), "Splash.java"), src)
print("rebranded as", a.name, "-", aliases, "launcher aliases")

# One-click build + install. Put your Morphe-patched YouTube Music APK (and optionally GmsCore.apk)
# in the input\ folder, plug in the phone with USB debugging on, then run install.bat.
param(
    [string]$Name = "Zolify",
    [string]$Tagline = "RIDE THE WAVE",
    [string]$Dev = "Nani",
    [string]$Apk = ""
)
# Remote config (optional): supabase\client.json = {"url": "...", "key": "<publishable key>"}
$sb = @{ url = ""; key = "" }
$cfg = Join-Path $PSScriptRoot "supabase\client.json"
if (Test-Path $cfg) { $j = Get-Content $cfg -Raw | ConvertFrom-Json; $sb.url = $j.url; $sb.key = $j.key }
$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
$build = Join-Path $root "build"
function Step($msg) { Write-Host "==> $msg" -ForegroundColor Cyan }
# Tools print warnings on stderr; only the exit code decides failure.
function Run($exe) {
    $ErrorActionPreference = "Continue"
    & $exe @args 2>&1 | ForEach-Object { "$_" }
    if ($LASTEXITCODE -ne 0) { throw "$exe failed (exit $LASTEXITCODE)" }
}

# --- tools -----------------------------------------------------------------
$sdk = @($env:ANDROID_HOME, $env:ANDROID_SDK_ROOT, "$env:LOCALAPPDATA\Android\Sdk") | Where-Object { $_ -and (Test-Path $_) } | Select-Object -First 1
if (-not $sdk) { throw "Android SDK not found. Install Android Studio (or the command-line tools)." }
$bt = Get-ChildItem "$sdk\build-tools" | Sort-Object { [version]($_.Name -replace '[^0-9.]', '') } | Select-Object -Last 1
$jar = Get-ChildItem "$sdk\platforms\*\android.jar" | Sort-Object FullName | Select-Object -Last 1
$adb = "$sdk\platform-tools\adb.exe"
foreach ($t in "java", "javac", "keytool", "python") { if (-not (Get-Command $t -ErrorAction SilentlyContinue)) { throw "$t not found on PATH." } }
$apktool = Join-Path $root "tools\apktool.jar"
if (-not (Test-Path $apktool)) {
    Step "Downloading apktool"
    New-Item -ItemType Directory -Force (Split-Path $apktool) | Out-Null
    Invoke-WebRequest "https://github.com/iBotPeaches/Apktool/releases/download/v2.12.1/apktool_2.12.1.jar" -OutFile $apktool
}
$ks = "$env:USERPROFILE\.android\debug.keystore"
if (-not (Test-Path $ks)) {
    Step "Creating signing key"
    New-Item -ItemType Directory -Force (Split-Path $ks) | Out-Null
    Run keytool -genkeypair -keystore $ks -storepass android -keypass android -alias androiddebugkey -keyalg RSA -keysize 2048 -validity 10000 -dname "CN=Android Debug,O=Android,C=US"
}

# --- input -----------------------------------------------------------------
if (-not $Apk) {
    $Apk = Get-ChildItem "$root\input\*.apk" | Where-Object { $_.Name -notmatch "gmscore" } | Select-Object -First 1 -ExpandProperty FullName
}
if (-not $Apk -or -not (Test-Path $Apk)) { throw "Put your Morphe YouTube Music APK in $root\input\ first." }

# --- build -----------------------------------------------------------------
Remove-Item -Recurse -Force $build -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force "$build\cls", "$build\dex" | Out-Null
Step "Unpacking $(Split-Path $Apk -Leaf)"
Run java -jar $apktool d -s -f $Apk -o "$build\app"
Step "Rebranding as $Name"
Run python "$root\rebrand.py" "$build\app" --name $Name --tagline $Tagline --dev $Dev "--sb-url=$($sb.url)" "--sb-key=$($sb.key)"
Step "Compiling landing page"
New-Item -ItemType Directory -Force "$build\src\com\nani\zolify" | Out-Null
Move-Item "$build\Splash.java" "$build\src\com\nani\zolify\Splash.java"
Run javac -encoding UTF-8 -source 8 -target 8 -nowarn -cp $jar.FullName -d "$build\cls" "$build\src\com\nani\zolify\Splash.java"
$classes = @(Get-ChildItem "$build\cls" -Recurse -Filter *.class | ForEach-Object FullName)
Run "$($bt.FullName)\d8.bat" --min-api 26 --lib $jar.FullName --output "$build\dex" @classes
$next = 1 + (Get-ChildItem "$build\app\classes*.dex" | ForEach-Object { if ($_.Name -match 'classes(\d*)\.dex') { [int]("0" + $matches[1]) } } | Measure-Object -Maximum).Maximum
Copy-Item "$build\dex\classes.dex" "$build\app\classes$next.dex"
Step "Building APK"
Run java -jar $apktool b "$build\app" -o "$build\unsigned.apk"
Run "$($bt.FullName)\zipalign.exe" -f -p 4 "$build\unsigned.apk" "$build\aligned.apk"
$out = Join-Path $root "$Name.apk"
Run "$($bt.FullName)\apksigner.bat" sign --ks $ks --ks-pass pass:android --out $out "$build\aligned.apk"
Step "Built $out"

# --- install ---------------------------------------------------------------
$ErrorActionPreference = "Continue"  # adb writes harmless notices to stderr
$devices = & $adb devices | Select-String "\tdevice$"
if (-not $devices) { Write-Host "No phone connected - copy $out to the phone and open it to install."; exit 0 }
$hasGms = & $adb shell pm list packages --user 0 app.revanced.android.gms 2>$null | Select-String "app.revanced.android.gms"
$gms = Get-ChildItem "$root\input\*.apk" | Where-Object { $_.Name -match "gmscore" } | Select-Object -First 1
if (-not $hasGms -and $gms) { Step "Installing GmsCore (Google sign-in)"; Run $adb install $gms.FullName }
Step "Installing $Name on the phone"
& $adb install -r $out
if ($LASTEXITCODE -ne 0) {
    Write-Host "Install failed. If the phone already has a differently-signed copy, uninstall it first:" -ForegroundColor Yellow
    Write-Host "  $adb uninstall app.morphe.android.apps.youtube.music"
    exit 1
}
Step "Done - open $Name on your phone"

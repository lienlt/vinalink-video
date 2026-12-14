# Factory V3.1 verification • NOT FOR RELEASE

Base `2bb9d4527e5dc7b2cce9d3d94c185cc44ce451d3`, Motion Educator `7ff07ee71d02ebc31ffc128da5a59351c413b1fd` (MIT). No submodules needed. Vinalink stays portrait 9:16, KHAI MỞ, human voice only. Style gate returned HOLD (no locked style, approved template or approval record). Only the upstream baseline is landscape.

## Evidence

- [Factory](tests.log) ran 12 tests. The original 3 passed on main. An added malformed WAV test initially raised EOFError. The adapter now rejects malformed or truncated WAVs before saving. The voice test uses silent PCM solely to test file handling. No narration or human approval was generated. Board GET returned 200 and POST returned 501.
- [Doctor](final-doctor.log) and [39 native tests](engine-test.log) passed, including the portrait render. Upstream tests regenerated two storyboard HTML reports. Restored both from the pinned commit before the measured run. Running tests concurrently with the benchmark can invalidate the cache.
- [Three stills versus six golden frames](look-stills.log). Native picture and mixed movie paths below are relative to the engine checkout. Human review is pending.
- The original adapter returned `HOLD: native isometric portrait required` for the only native Isometric sample. A path-specific benchmark exception leaves channel QA in force. As a negative control, running channel QA on segment 0 with expected duration 52.05 rejected its landscape shape, absent audio and short duration.
- No evaluation of Vietnamese narration, semantic alignment, branding, selective shot invalidation, long-form performance or release rights. Source contains pre-existing ElevenLabs audio. Mixkit FX were used inside the local sample only. No paid calls. No media distributed here.

## Environment and commands

Debian 13, Python 3.12.14, NumPy 2.3.5, Node 24.22.3, npm 11.19.1, Git 2.56.1, FFmpeg/FFprobe 7.1.5. Two CPU quota, 8 GiB cgroup RAM, 7.4 GiB initially available disk. No /dev/dri. Vietnamese font coverage includes DejaVu Sans and Noto Sans. Be Vietnam Pro was absent. Engine dependencies use MIT, OFL and GSAP standard terms. See upstream README for media and license details.

```sh
git clone --depth 1 -b main https://github.com/lienlt/vinalink-video.git factory
cd factory
git switch -c fix/native-runtime-verification
python3 -V
node -v
npm -v
git --version
ffmpeg -version
ffprobe -version
chromium --version
fc-list :lang=vi family
fc-match 'Be Vietnam Pro'
df -h .
free -h
cat /sys/fs/cgroup/{cpu.max,memory.max}
python3 scripts/style_gate.py  # HOLD expected
python3 bootstrap.py --primary-only
python3 -m unittest discover -s tests -v
cd engines/motion-educator
npm ci --ignore-scripts --no-audit --no-fund
```

The system Chromium 156 and the initial Playwright configuration lacked usable Vulkan WebGL2. System apt installation failed without root. The measured run used Playwright 1.52.0 and its Chromium Headless Shell 136.0.7103.25. On this host Chromium blocked ES3 by default. A local Node preload mapped the hard-coded ICD path to the extracted Mesa package and passed `--disable-gpu-driver-bug-workarounds` to the benchmark browser. This is an environment workaround scoped to local test processes. No engine file changed. The renderer reported ANGLE Vulkan 1.4.305 llvmpipe LLVM 19.1.7. Do not apply the browser flag globally.

```sh
# From engines/motion-educator, with the clone in $W/factory
W=$(cd ../../.. && pwd)
curl -fsSL https://deb.debian.org/debian/pool/main/m/mesa/mesa-vulkan-drivers_25.0.7-2+deb13u1_amd64.deb -o "$W/mesa.deb"
echo "caf2f7d296b7522efe74e40a74bce762a3ce84c33b53b5e54e1248ac2e0a13a5  $W/mesa.deb" | sha256sum -c -
dpkg-deb -x "$W/mesa.deb" "$W/mesa"
export PLAYWRIGHT_BROWSERS_PATH="$W/browsers"
npm install --prefix "$W/pw" --ignore-scripts --no-audit --no-fund playwright@1.52.0
"$W/pw/node_modules/.bin/playwright" install chromium --only-shell
export NODE_PATH="$W/pw/node_modules" LD_LIBRARY_PATH="$W/mesa/usr/lib/x86_64-linux-gnu"
# Save the following preload as $W/paths.cjs
cat > "$W/paths.cjs" <<'JS'
// Resolve the system ICD filename to the extracted Debian driver for Node and children.
const fs=require('node:fs'), cp=require('node:child_process')
const system='/usr/share/vulkan/icd.d/lvp_icd.json',local=__dirname+'/mesa'+system
const exists=fs.existsSync,spawn=cp.spawn
fs.existsSync=p=>exists(p===system?local:p)
cp.spawn=function(cmd,args,opts){
 if(opts?.env?.VK_ICD_FILENAMES===system && args.includes("--use-angle=vulkan")){args=[...args,"--disable-gpu-driver-bug-workarounds"];opts={...opts,env:{...opts.env,VK_ICD_FILENAMES:local}}}
 return spawn(cmd,args,opts)
}
require('node:module').syncBuiltinESMExports()
JS
export NODE_OPTIONS="--require=$W/paths.cjs"
node kit/tools/doctor.mjs
npm test
# Check git diff and restore only test-generated HTML changes in a clean checkout.
git diff --exit-code
film=examples/internet-dns
node kit/tools/render.mjs "$film" --stills 1.5,24,49
node kit/tools/lookmatch.mjs "$film"
# Fetch only the 18 files referenced in the native cue sheet.
mkdir -p kit/audio/lib/sfx
grep '^lib/sfx/' kit/audio/fetch.sh | grep -Ff <(grep -oE 'lib/sfx/[a-z_0-9]+.mp3' "$film/cues.json" | sort -u) |
while read -r file url; do curl -fsSL "$url" -o "kit/audio/$file"; done
(cd kit/audio && sha256sum -c --ignore-missing checksums.sha256)
cd ../..
python3 scripts/native_media.py render engines/motion-educator/examples/internet-dns --benchmark
# Repeat the same command for resume and again for a warm cache.
cd engines/motion-educator
python3 kit/audio/foley.py  # required for boing_1.wav
python3 kit/audio/mix.py "$film"
ffprobe -v error -show_format -show_streams -of json "$film/out/internet-dns.mp4"
ffmpeg -v error -xerror -i "$film/out/internet-dns.mp4" -f null -
node kit/tools/check.mjs "$film"
```

See [verified FX checksums](sfx-check.log). The optional full sound library and API key are unnecessary. The first stills were inspected before fixing WebGL2 because the supplied Isometric example uses Canvas 2D. The measured movie used the working Mesa setup.

## Native result

During [the forced run](before.log) the render child received SIGTERM after the first completed segment. This deliberate interruption produced a nonzero exit. With no writer left and unchanged dependencies, repeating the command [rendered 13 of 14 segments](after.log), 2,883 additional frames. [The first segment](proof.log) retained its inode, timestamp and SHA-256. A third invocation returned [CACHE_HIT](cache.log). See the [picture QA and 14 hashes](factory-cache.json). This verifies a stopped renderer child. A killed parent may still leave a lock.

The first mix failed on missing `lib/foley/boing_1.wav`. Running the pinned engine's foley.py supplied the effect. Native mix.py then used the existing example take, music and cue sheet. The generated Foley directory was moved outside the engine after mixing to restore the tested picture key. The adapter hashes local audio files too, so leaving new Foley in place invalidates that key.

[FFprobe](ffprobe.json) measured 1920×1080 H.264, 60 fps, 3,123 frames, 52.050 s. Stereo AAC 48 kHz also measured 52.050 s. Complete FFmpeg decode exited 0. [File hashes](hashes.log) identify the two local MP4s. [Mix report](mix.log) flags quiet effects at 41.81 and 47.71 seconds. Left unchanged for baseline fidelity. Reviewed 13 frames at 4-second intervals, showing the typed domain, lookup, packet routing and return home. No blank frame seen in the sample.

```sh
python3 scripts/native_media.py qa engines/motion-educator/examples/internet-dns/out/internet-dns.mp4 --expected 52.05 --report channel-qa.json
ffmpeg -v error -i engines/motion-educator/examples/internet-dns/out/internet-dns.mp4 -vf 'fps=1/4,scale=360:-2,tile=4x4' -frames:v 1 frames.jpg
```

[Channel QA](channel-qa.json) failed only on the expected portrait requirement. Measured −14.12 LUFS and −1.47 dBTP. No black/frozen candidates under the adapter thresholds. This does not authorize release.

[Native check](native-check.log) measured 0.0 s frozen time and loop SSIM 0.997. Golden-frame metrics matched. Reviewed all three reduced contact sheets and the comparison sheet. Mobile text legibility and listening remain unverified.

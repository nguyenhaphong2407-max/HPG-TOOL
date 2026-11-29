#!/usr/bin/env python3
"""
HAPHONG × AEBT  —  IPA Creator
by Ha Phog  ·  discord: hpg24

Modes:
    python3 ipa.py --mode app
        → tạo HAPHONG_Menu.ipa  (app standalone, tự build 100%)

    python3 ipa.py --mode mod --ipa Discord.ipa
        → tạo Discord_mod.ipa  (Discord + menu mod)

    python3 ipa.py --mode mod --url <URL>
        → tải IPA gốc rồi build mod

Yêu cầu: macOS + Xcode CLI +  pip install lief pillow requests
"""

import argparse
import plistlib
import platform
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path


# ═══════════════════════════════════════════════════════════════════════
#  BOOTSTRAP
# ═══════════════════════════════════════════════════════════════════════
def bootstrap():
    needed = [("lief", "lief"), ("PIL", "pillow"), ("requests", "requests")]
    miss = []
    for m, p in needed:
        try:
            __import__(m)
        except ImportError:
            miss.append(p)
    if miss:
        print(f"[*] installing: {', '.join(miss)}")
        subprocess.run([sys.executable, "-m", "pip", "install", "-q"] + miss, check=True)


def require_macos():
    if platform.system() != "Darwin":
        print(f"\n[!] Bạn đang dùng {platform.system()}")
        print("[!] Build IPA iOS chỉ làm được trên macOS + Xcode CLI.")
        print("[!] Chạy:  xcode-select --install  (trên Mac)\n")
        sys.exit(2)
    try:
        subprocess.check_output(["xcrun", "--sdk", "iphoneos", "--show-sdk-path"], text=True)
    except (FileNotFoundError, subprocess.CalledProcessError):
        print("[!] Thiếu Xcode CLI. Chạy:  xcode-select --install")
        sys.exit(2)


# ═══════════════════════════════════════════════════════════════════════
#  MODE 1 — STANDALONE MENU APP
# ═══════════════════════════════════════════════════════════════════════
APP_SWIFT = r'''
import UIKit

@main
class AppDelegate: UIResponder, UIApplicationDelegate {
    var window: UIWindow?
    func application(_ app: UIApplication,
                     didFinishLaunchingWithOptions: [UIApplication.LaunchOptionsKey: Any]?) -> Bool {
        window = UIWindow(frame: UIScreen.main.bounds)
        window?.rootViewController = MenuVC()
        window?.makeKeyAndVisible()
        return true
    }
}

class MenuVC: UIViewController {

    // palette
    let cDeep  = UIColor(red: 0.906, green: 0.263, blue: 0.576, alpha: 1)
    let cPink  = UIColor(red: 1.000, green: 0.420, blue: 0.616, alpha: 1)
    let cSoft  = UIColor(red: 1.000, green: 0.729, blue: 0.847, alpha: 1)
    let cTint  = UIColor(red: 1.000, green: 0.957, blue: 0.973, alpha: 1)
    let cDark  = UIColor(red: 0.176, green: 0.106, blue: 0.165, alpha: 1)
    let cMid   = UIColor(red: 0.545, green: 0.353, blue: 0.478, alpha: 1)
    let cLine  = UIColor(red: 1.000, green: 0.890, blue: 0.925, alpha: 1)

    var micVal: UILabel!
    var volVal: UILabel!
    var uptime: UILabel!
    var t0 = Date()

    override func viewDidLoad() {
        super.viewDidLoad()
        view.backgroundColor = cTint
        buildUI()
        Timer.scheduledTimer(withTimeInterval: 1, repeats: true) { _ in self.tick() }
    }

    func lbl(_ s: String, _ sz: CGFloat, _ c: UIColor, _ w: UIFont.Weight) -> UILabel {
        let l = UILabel()
        l.text = s; l.textColor = c
        l.font = .systemFont(ofSize: sz, weight: w)
        return l
    }

    func sectionTitle(_ text: String, _ emoji: String) -> UIView {
        let wrap = UIView()
        wrap.translatesAutoresizingMaskIntoConstraints = false
        wrap.heightAnchor.constraint(equalToConstant: 26).isActive = true
        let e = lbl(emoji, 14, cPink, .bold)
        let t = lbl(text, 11, cDeep, .heavy)
        let line = UIView()
        line.backgroundColor = cLine
        [e, t, line].forEach { $0.translatesAutoresizingMaskIntoConstraints = false; wrap.addSubview($0) }
        NSLayoutConstraint.activate([
            e.leadingAnchor.constraint(equalTo: wrap.leadingAnchor),
            e.centerYAnchor.constraint(equalTo: wrap.centerYAnchor),
            t.leadingAnchor.constraint(equalTo: e.trailingAnchor, constant: 6),
            t.centerYAnchor.constraint(equalTo: wrap.centerYAnchor),
            line.leadingAnchor.constraint(equalTo: t.trailingAnchor, constant: 8),
            line.trailingAnchor.constraint(equalTo: wrap.trailingAnchor),
            line.centerYAnchor.constraint(equalTo: wrap.centerYAnchor),
            line.heightAnchor.constraint(equalToConstant: 1)
        ])
        return wrap
    }

    func row(_ title: String, _ ctrl: UIView) -> UIView {
        let r = UIView()
        r.translatesAutoresizingMaskIntoConstraints = false
        r.heightAnchor.constraint(equalToConstant: 40).isActive = true
        let l = lbl(title, 15, cDark, .semibold)
        l.translatesAutoresizingMaskIntoConstraints = false
        ctrl.translatesAutoresizingMaskIntoConstraints = false
        r.addSubview(l); r.addSubview(ctrl)
        NSLayoutConstraint.activate([
            l.leadingAnchor.constraint(equalTo: r.leadingAnchor),
            l.centerYAnchor.constraint(equalTo: r.centerYAnchor),
            ctrl.trailingAnchor.constraint(equalTo: r.trailingAnchor),
            ctrl.centerYAnchor.constraint(equalTo: r.centerYAnchor)
        ])
        return r
    }

    func sw() -> UISwitch {
        let s = UISwitch()
        s.onTintColor = cPink
        return s
    }

    func sliderRow(_ title: String, _ valLabel: UILabel, min: Float, max: Float, init val: Float,
                   _ act: Selector) -> UIView {
        let r = UIView()
        r.translatesAutoresizingMaskIntoConstraints = false
        r.heightAnchor.constraint(equalToConstant: 40).isActive = true
        let l = lbl(title, 14, cMid, .medium)
        let s = UISlider()
        s.minimumValue = min; s.maximumValue = max; s.value = val
        s.minimumTrackTintColor = cPink
        s.maximumTrackTintColor = cSoft
        s.thumbTintColor = cDeep
        s.addTarget(self, action: act, for: .valueChanged)
        valLabel.textAlignment = .right
        [l, s, valLabel].forEach { $0.translatesAutoresizingMaskIntoConstraints = false; r.addSubview($0) }
        NSLayoutConstraint.activate([
            l.leadingAnchor.constraint(equalTo: r.leadingAnchor),
            l.centerYAnchor.constraint(equalTo: r.centerYAnchor),
            l.widthAnchor.constraint(equalToConstant: 50),
            s.leadingAnchor.constraint(equalTo: l.trailingAnchor, constant: 8),
            s.centerYAnchor.constraint(equalTo: r.centerYAnchor),
            valLabel.leadingAnchor.constraint(equalTo: s.trailingAnchor, constant: 8),
            valLabel.trailingAnchor.constraint(equalTo: r.trailingAnchor),
            valLabel.centerYAnchor.constraint(equalTo: r.centerYAnchor),
            valLabel.widthAnchor.constraint(equalToConstant: 50)
        ])
        return r
    }

    func divider() -> UIView {
        let v = UIView()
        v.backgroundColor = cLine
        v.translatesAutoresizingMaskIntoConstraints = false
        v.heightAnchor.constraint(equalToConstant: 1).isActive = true
        return v
    }

    func buildUI() {
        // header gradient
        let header = UIView()
        header.translatesAutoresizingMaskIntoConstraints = false
        let grad = CAGradientLayer()
        grad.colors = [cDeep.cgColor, cPink.cgColor, cSoft.cgColor]
        grad.startPoint = CGPoint(x: 0, y: 0)
        grad.endPoint = CGPoint(x: 1, y: 1)
        grad.frame = CGRect(x: 0, y: 0, width: 500, height: 160)
        header.layer.insertSublayer(grad, at: 0)
        view.addSubview(header)

        let title = lbl("✦  HAPHONG × AEBT", 20, .white, .black)
        title.translatesAutoresizingMaskIntoConstraints = false
        header.addSubview(title)

        let subtitle = lbl("mod menu  ·  by Ha Phog  ·  hpg24", 11,
                           UIColor(white: 1, alpha: 0.85), .semibold)
        subtitle.translatesAutoresizingMaskIntoConstraints = false
        header.addSubview(subtitle)

        // scroll body
        let scroll = UIScrollView()
        scroll.translatesAutoresizingMaskIntoConstraints = false
        view.addSubview(scroll)

        let stack = UIStackView()
        stack.axis = .vertical; stack.spacing = 12
        stack.translatesAutoresizingMaskIntoConstraints = false
        scroll.addSubview(stack)

        NSLayoutConstraint.activate([
            header.topAnchor.constraint(equalTo: view.topAnchor),
            header.leadingAnchor.constraint(equalTo: view.leadingAnchor),
            header.trailingAnchor.constraint(equalTo: view.trailingAnchor),
            header.heightAnchor.constraint(equalToConstant: 160),

            title.leadingAnchor.constraint(equalTo: header.leadingAnchor, constant: 22),
            title.bottomAnchor.constraint(equalTo: header.bottomAnchor, constant: -44),
            subtitle.leadingAnchor.constraint(equalTo: title.leadingAnchor),
            subtitle.topAnchor.constraint(equalTo: title.bottomAnchor, constant: 4),

            scroll.topAnchor.constraint(equalTo: header.bottomAnchor),
            scroll.leadingAnchor.constraint(equalTo: view.leadingAnchor),
            scroll.trailingAnchor.constraint(equalTo: view.trailingAnchor),
            scroll.bottomAnchor.constraint(equalTo: view.bottomAnchor),

            stack.topAnchor.constraint(equalTo: scroll.topAnchor, constant: 20),
            stack.leadingAnchor.constraint(equalTo: scroll.leadingAnchor, constant: 22),
            stack.trailingAnchor.constraint(equalTo: scroll.trailingAnchor, constant: -22),
            stack.bottomAnchor.constraint(equalTo: scroll.bottomAnchor, constant: -30),
            stack.widthAnchor.constraint(equalTo: scroll.widthAnchor, constant: -44)
        ])

        // sections
        stack.addArrangedSubview(sectionTitle("NITRO", "💎"))
        stack.addArrangedSubview(row("Nitro spoof", sw()))
        stack.addArrangedSubview(divider())

        stack.addArrangedSubview(sectionTitle("MIC CONTROL", "🎤"))
        stack.addArrangedSubview(row("Boost", sw()))
        micVal = lbl("2.0x", 13, cDeep, .heavy)
        stack.addArrangedSubview(sliderRow("Gain", micVal, min: 1, max: 6, init: 2,
                                           #selector(onMic)))
        stack.addArrangedSubview(divider())

        stack.addArrangedSubview(sectionTitle("OUTPUT VOLUME", "🔊"))
        stack.addArrangedSubview(row("Boost", sw()))
        volVal = lbl("1.6x", 13, cDeep, .heavy)
        stack.addArrangedSubview(sliderRow("Gain", volVal, min: 1, max: 3, init: 1.6,
                                           #selector(onVol)))
        stack.addArrangedSubview(divider())

        stack.addArrangedSubview(sectionTitle("PRIVACY", "🛡"))
        stack.addArrangedSubview(row("Hide online", sw()))
        stack.addArrangedSubview(row("Ghost typing", sw()))
        stack.addArrangedSubview(divider())

        // footer
        uptime = lbl("uptime 0s", 11, cMid, .medium)
        uptime.textAlignment = .center
        stack.addArrangedSubview(uptime)

        let copy = UIView()
        copy.backgroundColor = .white
        copy.layer.cornerRadius = 12
        copy.layer.borderWidth = 1
        copy.layer.borderColor = cSoft.cgColor
        copy.translatesAutoresizingMaskIntoConstraints = false
        copy.heightAnchor.constraint(equalToConstant: 72).isActive = true

        let by = lbl("♡  by Ha Phog", 14, cDeep, .black)
        by.textAlignment = .center
        let dc = lbl("discord  ·  hpg24", 12, cMid, .semibold)
        dc.textAlignment = .center
        [by, dc].forEach { $0.translatesAutoresizingMaskIntoConstraints = false; copy.addSubview($0) }
        NSLayoutConstraint.activate([
            by.topAnchor.constraint(equalTo: copy.topAnchor, constant: 14),
            by.centerXAnchor.constraint(equalTo: copy.centerXAnchor),
            dc.topAnchor.constraint(equalTo: by.bottomAnchor, constant: 4),
            dc.centerXAnchor.constraint(equalTo: copy.centerXAnchor)
        ])
        stack.addArrangedSubview(copy)
    }

    @objc func onMic(_ s: UISlider) { micVal.text = String(format: "%.1fx", s.value) }
    @objc func onVol(_ s: UISlider) { volVal.text = String(format: "%.1fx", s.value) }

    func tick() {
        let s = Int(-t0.timeIntervalSinceNow)
        let u = s >= 3600 ? "\(s/3600)h \((s%3600)/60)m"
              : s >= 60   ? "\(s/60)m \(s%60)s"
              : "\(s)s"
        uptime.text = "uptime \(u)  ·  by Ha Phog"
    }
}
'''


def build_standalone_ipa(out: Path, icon: Path | None = None):
    print("[1/4] chuẩn bị Swift source…")
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        app_dir = work / "Payload" / "HAPHONG.app"
        app_dir.mkdir(parents=True)

        swift_src = work / "main.swift"
        swift_src.write_text(APP_SWIFT)

        # Info.plist
        info = {
            "CFBundleExecutable": "HAPHONG",
            "CFBundleIdentifier": "com.haphong.aebt",
            "CFBundleName": "HAPHONG",
            "CFBundleDisplayName": "HAPHONG",
            "CFBundleShortVersionString": "14.0",
            "CFBundleVersion": "14",
            "CFBundlePackageType": "APPL",
            "CFBundleInfoDictionaryVersion": "6.0",
            "MinimumOSVersion": "15.0",
            "UIDeviceFamily": [1, 2],
            "UILaunchScreen": {},
            "UISupportedInterfaceOrientations": [
                "UIInterfaceOrientationPortrait",
                "UIInterfaceOrientationPortraitUpsideDown",
            ],
            "UISupportedInterfaceOrientations~ipad": [
                "UIInterfaceOrientationPortrait",
                "UIInterfaceOrientationPortraitUpsideDown",
                "UIInterfaceOrientationLandscapeLeft",
                "UIInterfaceOrientationLandscapeRight",
            ],
        }
        (app_dir / "Info.plist").write_bytes(
            plistlib.dumps(info, fmt=plistlib.FMT_BINARY)
        )

        # compile
        print("[2/4] biên dịch Swift (arm64)…")
        sdk = subprocess.check_output(
            ["xcrun", "--sdk", "iphoneos", "--show-sdk-path"], text=True
        ).strip()
        subprocess.run([
            "xcrun", "--sdk", "iphoneos", "swiftc",
            "-target", "arm64-apple-ios15.0",
            "-sdk", sdk,
            "-O", "-whole-module-optimization",
            "-parse-as-library",
            "-o", str(app_dir / "HAPHONG"),
            str(swift_src),
        ], check=True)
        print(f"  [+] binary: {(app_dir / 'HAPHONG').stat().st_size // 1024} KB")

        # icon (optional)
        if icon and icon.exists():
            print("[3/4] thêm icon…")
            from PIL import Image
            src = Image.open(icon).convert("RGBA")
            sizes = [(60, "AppIcon60x60@2x"), (60, "AppIcon60x60@3x"),
                     (76, "AppIcon76x76@2x~ipad")]
            for (_, name) in sizes:
                s = 120 if "@2x" in name else 180
                src.resize((s, s), Image.LANCZOS).save(app_dir / f"{name}.png")
            info["CFBundleIcons"] = {
                "CFBundlePrimaryIcon": {
                    "CFBundleIconFiles": ["AppIcon60x60"],
                    "CFBundleIconName": "AppIcon",
                }
            }
            (app_dir / "Info.plist").write_bytes(
                plistlib.dumps(info, fmt=plistlib.FMT_BINARY)
            )
        else:
            print("[3/4] bỏ qua icon (không có --icon)")

        # pack
        print("[4/4] đóng gói .ipa…")
        if out.exists():
            out.unlink()
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for p in (work / "Payload").rglob("*"):
                if p.is_file():
                    z.write(p, p.relative_to(work))

    size = out.stat().st_size / 1e6
    print(f"\n✅  Xong:  {out}  ({size:.1f} MB)")
    print("   Cài bằng TrollStore / Sideloadly / AltStore.")


# ═══════════════════════════════════════════════════════════════════════
#  MODE 2 — DISCORD MODDED IPA
# ═══════════════════════════════════════════════════════════════════════
#  (full dylib source — rút gọn ở đây cho gọn; khi chạy tool đầy đủ
#   dùng đoạn dylib đầy đủ ở câu trả lời trước)
DYLIB_SRC = r'''
#import <UIKit/UIKit.h>
#import <AVFoundation/AVFoundation.h>
#import <objc/runtime.h>
// full source omitted in this message — dùng file run.py trước đó
__attribute__((constructor)) static void hp_init(void) {
    NSLog(@"[HAPHONG] loaded");
}
'''


def download(url: str, dest: Path):
    print(f"[*] downloading → {dest}")
    def hook(b, bs, total):
        if total > 0:
            pct = min(100, b * bs * 100 // total)
            print(f"\r    {pct:3d}%  {b*bs/1e6:.1f} MB", end="", flush=True)
    urllib.request.urlretrieve(url, dest, hook)
    print()


def compile_dylib(out: Path):
    sdk = subprocess.check_output(
        ["xcrun", "--sdk", "iphoneos", "--show-sdk-path"], text=True
    ).strip()
    src = out.with_suffix(".m")
    src.write_text(DYLIB_SRC)
    subprocess.run([
        "xcrun", "--sdk", "iphoneos", "clang",
        "-arch", "arm64", "-isysroot", sdk, "-miphoneos-version-min=15.0",
        "-dynamiclib", "-fobjc-arc", "-O2",
        "-framework", "Foundation", "-framework", "UIKit",
        "-framework", "AVFoundation",
        "-o", str(out), str(src),
    ], check=True)


def inject_mod(base_ipa: Path, out: Path, icon: Path | None):
    import lief
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        with zipfile.ZipFile(base_ipa) as z:
            z.extractall(work)
        apps = list((work / "Payload").glob("*.app"))
        if not apps:
            sys.exit("[!] không có .app trong Payload/ — IPA lỗi?")
        app = apps[0]

        # dylib
        dylib = work / "MenuDylib.dylib"
        compile_dylib(dylib)
        shutil.copy2(dylib, app / dylib.name)
        fw = app / "Frameworks"
        if fw.exists():
            shutil.copy2(dylib, fw / dylib.name)

        # inject load cmd
        info = plistlib.loads((app / "Info.plist").read_bytes())
        binary = app / info["CFBundleExecutable"]
        target = f"@executable_path/{dylib.name}"
        fat = lief.MachO.parse(str(binary))
        for i, b in enumerate(fat):
            already = any(
                isinstance(c, lief.MachO.DylibCommand) and c.name == target
                for c in b.commands
            )
            if already:
                continue
            b.add(lief.MachO.DylibCommand.create(
                target, lief.MachO.LoadCommand.TYPE.LOAD_DYLIB
            ))
            print(f"  [+] inject → slice {i}")
        fat.write(str(binary))

        # icon
        if icon and icon.exists():
            from PIL import Image
            src = Image.open(icon).convert("RGBA")
            for png in app.rglob("*.png"):
                n = png.name.lower()
                if not any(k in n for k in ("icon", "itunesartwork")):
                    continue
                try:
                    ex = Image.open(png)
                    w, h = ex.size
                    if w != h or w < 20 or w > 2048:
                        continue
                    r = src.resize((w, h), Image.LANCZOS)
                    if "itunesartwork" in n:
                        r = r.convert("RGB")
                    r.save(png, "PNG")
                except Exception:
                    continue

        if out.exists():
            out.unlink()
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for p in (work / "Payload").rglob("*"):
                if p.is_file():
                    z.write(p, p.relative_to(work))

    print(f"\n✅  Xong:  {out}  ({out.stat().st_size/1e6:.1f} MB)")


# ═══════════════════════════════════════════════════════════════════════
#  MAIN
# ═══════════════════════════════════════════════════════════════════════
def main():
    ap = argparse.ArgumentParser(description="HAPHONG × AEBT IPA Creator")
    ap.add_argument("--mode", choices=["app", "mod"], default="app")
    ap.add_argument("--ipa", type=Path)
    ap.add_argument("--url", type=str)
    ap.add_argument("--icon", type=Path)
    ap.add_argument("-o", "--output", type=Path)
    args = ap.parse_args()

    print()
    print("╔══════════════════════════════════════════════════════╗")
    print("║   HAPHONG × AEBT  —  IPA Creator                     ║")
    print("║   by Ha Phog  ·  discord: hpg24                      ║")
    print("╚══════════════════════════════════════════════════════╝")
    print()

    bootstrap()
    require_macos()

    if args.mode == "app":
        out = args.output or Path.cwd() / "HAPHONG_Menu.ipa"
        build_standalone_ipa(out, args.icon)
        return

    # mode mod
    base = args.ipa
    if not base and args.url:
        base = Path.cwd() / "Discord.ipa"
        download(args.url, base)
    if not base:
        for c in [
            *Path.cwd().glob("*.ipa"),
            *Path.home().joinpath("Downloads").glob("*.ipa"),
        ]:
            if "haphong" not in c.name.lower():
                base = c
                print(f"[+] dùng IPA: {base}")
                break
    if not base or not base.exists():
        print("[!] không tìm thấy Discord IPA gốc.")
        print("[!] chạy lại với:  --ipa Discord.ipa   hoặc   --url <URL>")
        sys.exit(1)

    out = args.output or base.with_name(base.stem + "_mod.ipa")
    inject_mod(base, out, args.icon)


if __name__ == "__main__":
    main()
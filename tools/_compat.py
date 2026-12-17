"""跨平台兼容辅助（Windows / macOS / Linux）：字体查找、PIL 字体加载、Chromium 启动。"""
import os
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOCAL_FONTS = os.path.join(ROOT, 'templates', 'fonts')

# 字体角色 → 多平台候选路径列表，每项为 (路径, ttc_index)
FONT_CANDIDATES = {
    'noto-serif-sc': [
        ('/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc', 2),
        ('/usr/share/fonts/noto-cjk/NotoSerifCJK-Regular.ttc', 2),
        (os.path.join(LOCAL_FONTS, 'NotoSerifSC-Regular.ttf'), None),
        (os.path.join(LOCAL_FONTS, 'NotoSerifCJK-Regular.ttc'), 2),
        (r'C:\Windows\Fonts\stsong.ttf', None),
        (r'C:\Windows\Fonts\simsun.ttc', 0),
        (r'C:\Windows\Fonts\msyh.ttc', 0),
        ('/System/Library/Fonts/Supplemental/Songti.ttc', 0),
        ('/System/Library/Fonts/Songti.ttc', 0),
        ('/System/Library/Fonts/PingFang.ttc', 0),
    ],
    'cormorant': [
        ('/usr/share/fonts/truetype/sand-box/google/Cormorant Garamond/CormorantGaramond-VariableFont_wght.ttf', None),
        (os.path.join(LOCAL_FONTS, 'CormorantGaramond-Regular.ttf'), None),
        (r'C:\Windows\Fonts\georgia.ttf', None),
        (r'C:\Windows\Fonts\times.ttf', None),
        ('/System/Library/Fonts/Supplemental/Georgia.ttf', None),
        ('/Library/Fonts/Georgia.ttf', None),
    ],
    'cormorant-i': [
        ('/usr/share/fonts/truetype/sand-box/google/Cormorant Garamond/CormorantGaramond-Italic-VariableFont_wght.ttf', None),
        (os.path.join(LOCAL_FONTS, 'CormorantGaramond-Italic.ttf'), None),
        (r'C:\Windows\Fonts\georgiai.ttf', None),
        (r'C:\Windows\Fonts\timesi.ttf', None),
        ('/System/Library/Fonts/Supplemental/Georgia Italic.ttf', None),
        ('/Library/Fonts/Georgia Italic.ttf', None),
    ],
    'marcellus': [
        ('/usr/share/fonts/truetype/sand-box/google/Marcellus/Marcellus-Regular.ttf', None),
        (os.path.join(LOCAL_FONTS, 'Marcellus-Regular.ttf'), None),
        (r'C:\Windows\Fonts\georgia.ttf', None),
        (r'C:\Windows\Fonts\times.ttf', None),
        ('/System/Library/Fonts/Supplemental/Georgia.ttf', None),
        ('/Library/Fonts/Georgia.ttf', None),
    ],
    'jost': [
        ('/usr/share/fonts/truetype/sand-box/google/Jost/Jost-VariableFont_wght.ttf', None),
        (os.path.join(LOCAL_FONTS, 'Jost-Regular.ttf'), None),
        (r'C:\Windows\Fonts\segoeui.ttf', None),
        (r'C:\Windows\Fonts\arial.ttf', None),
        ('/System/Library/Fonts/Helvetica.ttc', 0),
        ('/System/Library/Fonts/Supplemental/Arial.ttf', None),
    ],
}

PIL_CJK_CANDIDATES = [
    ('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', 2),
    ('/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc', 2),
    (r'C:\Windows\Fonts\msyh.ttc', 0),
    (r'C:\Windows\Fonts\simhei.ttf', None),
    (r'C:\Windows\Fonts\simsun.ttc', 0),
    ('/System/Library/Fonts/PingFang.ttc', 0),
    ('/System/Library/Fonts/STHeiti Medium.ttc', 0),
]


def resolve_font(spec):
    """按代号或路径解析字体，返回 (path, ttc_index)；找不到返回 (None, None)。"""
    if spec in FONT_CANDIDATES:
        for path, idx in FONT_CANDIDATES[spec]:
            if os.path.exists(path):
                return path, idx
        return None, None
    path, _, num = (spec or '').partition('#')
    if path and os.path.exists(path):
        return path, (int(num) if num else (0 if path.lower().endswith('.ttc') else None))
    return None, None


def load_pil_font(size):
    """跨平台加载中文字体给 PIL ImageDraw 使用。"""
    from PIL import ImageFont
    for path, idx in PIL_CJK_CANDIDATES:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size, index=idx) if idx is not None else ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def find_chromium_executable():
    """自动检测本机 Chrome / Edge / Chromium 可执行文件路径；找不到返回 None（改用 Playwright 内置）。"""
    candidates = [
        # Windows
        r'C:\Program Files\Google\Chrome\Application\chrome.exe',
        r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',
        os.path.expandvars(r'%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe'),
        r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
        r'C:\Program Files\Microsoft\Edge\Application\msedge.exe',
        # macOS
        '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
        '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
        # Linux
        '/usr/bin/google-chrome',
        '/usr/bin/chromium',
        '/usr/bin/chromium-browser',
    ]
    for p in candidates:
        if p and os.path.exists(p):
            return p
    for cmd in ('google-chrome', 'chromium', 'chromium-browser', 'chrome', 'msedge'):
        found = shutil.which(cmd)
        if found:
            return found
    return None


def launch_chromium(playwright):
    """跨平台启动 Chromium：优先本机 Chrome/Edge，找不到再回退 Playwright 内置浏览器。"""
    exe = find_chromium_executable()
    if exe:
        return playwright.chromium.launch(executable_path=exe, args=['--no-sandbox'])
    return playwright.chromium.launch(args=['--no-sandbox'])

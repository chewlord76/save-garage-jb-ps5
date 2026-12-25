"""Package Save Garage engine/ui/assets into android/app/src/main/assets/sg.zip.

Mobile CSS/JS adaptations credited to Billyym1 (https://github.com/Billyym1/savegarage-apk.).
"""
from __future__ import annotations

import pathlib
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT_ZIP = pathlib.Path(__file__).resolve().parent / 'app' / 'src' / 'main' / 'assets' / 'sg.zip'

INCLUDE_DIRS = ('engine', 'ui', 'assets', 'vendor')
INCLUDE_FILES = ('LICENSE', 'NOTICE', 'CREDITS.md')
SKIP_PARTS = {'__pycache__'}
SKIP_SUFFIXES = {'.pyc', '.pyo'}

PHONE_CSS = """
/* Phone layout (adapted from Billyym1/savegarage-apk.) */
.toast.pb-toast { top: 12px !important; bottom: auto !important; }
.toast.pb-toast .pb-card { max-height: calc(100vh - 24px) !important; overflow-y: auto !important;
    overscroll-behavior: contain !important; touch-action: pan-y !important; }
dialog[open] { overscroll-behavior: contain; max-height: calc(100vh - 24px); overflow-y: auto; }
.pb-raw pre { overscroll-behavior: contain; }
#mast { position: relative !important; top: auto !important; }
#pending { flex-direction: column !important; align-items: stretch !important; max-height: 45vh !important;
    overflow-y: auto !important; overscroll-behavior: contain; padding: 4px 12px 8px !important; }
#pending::before { content: ""; position: static !important; box-shadow: none !important; display: block;
    width: 44px; height: 4px; margin: 2px auto 6px; border-radius: 2px; background: #8f86a8; }
#pending .sum { cursor: pointer; margin: 0 !important; }
#pending .sum small { display: none !important; }
#pending #pending-title { font-size: 18px !important; line-height: 1.2 !important; }
#pending .row { display: flex !important; flex-direction: row !important; flex-wrap: nowrap !important; gap: 8px !important;
    margin-top: 8px !important; }
#pending .row > * { flex: 1 1 0 !important; min-width: 0 !important; width: auto !important;
    min-height: 44px !important; padding: 6px 8px !important; margin: 0 !important; font-size: 14px !important; }
#pending.sg-mini > :not(.sum) { display: none !important; }
#pending.sg-mini .sum > :not(#pending-title) { display: none !important; }
#pending.sg-mini #pending-title::after { content: "  \\25B2"; font-size: 12px; }
"""

PHONE_JS = """
// Phone app: the save panel folds away by tapping its title or swiping it down (Billyym1/savegarage-apk.).
(() => {
  const panel = document.getElementById('pending');
  if (!panel) return;
  let y = null;
  const fold = on => panel.classList.toggle('sg-mini', on);
  panel.addEventListener('click', e => {
    if (e.target.closest('.sum, .sg-grip') && !e.target.closest('button, a, input')) {
      fold(!panel.classList.contains('sg-mini'));
    }
  });
  panel.addEventListener('touchstart', e => { y = e.touches[0].clientY; }, {passive: true});
  panel.addEventListener('touchend', e => {
    if (y === null) return;
    const moved = e.changedTouches[0].clientY - y;
    y = null;
    if (Math.abs(moved) > 40 && panel.scrollTop === 0) fold(moved > 0);
  }, {passive: true});
})();
"""


def patch_app_js(text: str) -> str:
    text = text.replace('AbortSignal.timeout(30000)', 'AbortSignal.timeout(120000)')
    text = text.replace('on this computer', 'on this phone')
    needle = "      const response = await fetch('/api/local-file?"
    hook = "      if (action === 'local-export' && window.SG) { window.SG.exportFile(st.selectionId, current.inner); return; }\n"
    if hook not in text:
        if needle not in text:
            raise RuntimeError('Could not locate local-export fetch hook in ui/app.js')
        text = text.replace(needle, hook + needle, 1)
    if 'sg-mini' not in text:
        text = text + '\n' + PHONE_JS
    return text


def patch_styles_css(text: str) -> str:
    if '#pending.sg-mini' not in text:
        text = text + '\n' + PHONE_CSS
    return text


def main() -> int:
    elf = ROOT / 'assets' / 'ps5' / 'savegarage-jb-ps5.elf'
    if not elf.is_file():
        raise FileNotFoundError(f'Missing PS5 payload ELF: {elf}')

    OUT_ZIP.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with zipfile.ZipFile(OUT_ZIP, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for top in INCLUDE_FILES:
            p = ROOT / top
            if p.is_file():
                zf.write(p, top)
                count += 1
        for folder in INCLUDE_DIRS:
            base = ROOT / folder
            if not base.is_dir():
                continue
            for p in sorted(base.rglob('*')):
                if not p.is_file():
                    continue
                if any(part in SKIP_PARTS for part in p.parts) or p.suffix in SKIP_SUFFIXES:
                    continue
                rel = p.relative_to(ROOT).as_posix()
                if rel == 'ui/app.js':
                    zf.writestr(rel, patch_app_js(p.read_text('utf-8')).encode('utf-8'))
                elif rel == 'ui/styles.css':
                    zf.writestr(rel, patch_styles_css(p.read_text('utf-8')).encode('utf-8'))
                else:
                    zf.write(p, rel)
                count += 1

    with zipfile.ZipFile(OUT_ZIP, 'r') as zf:
        assert 'assets/ps5/savegarage-jb-ps5.elf' in zf.namelist(), 'ELF missing from sg.zip'
        assert 'window.SG.exportFile' in zf.read('ui/app.js').decode('utf-8'), 'Android export hook missing'
        assert 'AbortSignal.timeout(120000)' in zf.read('ui/app.js').decode('utf-8'), 'Android timeout patch missing'

    print(f'Wrote {OUT_ZIP} ({count} files, {OUT_ZIP.stat().st_size:,} bytes)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

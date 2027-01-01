# Adapted from Billyym1/savegarage-apk. (https://github.com/Billyym1/savegarage-apk.)
import hashlib
import io
import os
import shutil
import sys
import threading
import time
import traceback
import zipfile

# Android refuses to copy file security labels (extended attributes):
# copy file contents and times without them.
shutil._copyxattr = lambda *args, **kwargs: None

upload = {"sent": 0, "total": 0}


def _zip_sha256(zip_path):
    h = hashlib.sha256()
    with open(zip_path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def start(zip_path, files_dir):
    try:
        root = os.path.join(files_dir, "sg")
        stamp_file = os.path.join(root, ".stamp")
        want_stamp = _zip_sha256(zip_path)
        have_stamp = ""
        try:
            with open(stamp_file, "r", encoding="ascii") as f:
                have_stamp = f.read().strip()
        except OSError:
            pass
        if have_stamp != want_stamp or not os.path.isfile(os.path.join(root, "engine", "app.py")):
            shutil.rmtree(root, ignore_errors=True)
            with zipfile.ZipFile(zip_path) as z:
                z.extractall(root)
            with open(stamp_file, "w", encoding="ascii") as f:
                f.write(want_stamp)
        os.environ["SAVEGARAGE_NETIFS"] = "1"
        os.environ["SAVEGARAGE_INPROC"] = "1"  # no child processes on a phone
        os.environ["SAVEGARAGE_NO_BROWSER"] = "1"
        os.environ["SAVEGARAGE_HTTP"] = "python"  # use engine/curlshim.py (no curl binary on Android)
        os.environ["SAVEGARAGE_DATA"] = os.path.join(files_dir, "data")
        os.environ["HOME"] = files_dir
        for sub in ("vendor", os.path.join("engine", "workers"), "engine"):
            sys.path.insert(0, os.path.join(root, sub))
        sys.argv = ["savegarage"]
        import app
        try:
            track_upload()
        except Exception:
            pass  # no upload percentage; everything else still works
        app.main()
        return "Save Garage stopped"
    except BaseException:
        return traceback.format_exc()


def track_upload():
    import jbps5
    send = jbps5._request

    class Counted(io.BytesIO):
        def read(self, *args):
            chunk = super().read(*args)
            upload["sent"] = self.tell()
            return chunk

    def request(method, url, body=None, headers=None, **kw):
        if "/api/jb/push" in url and body:
            upload.update(sent=0, total=len(body))
            body = Counted(body)
        return send(method, url, body=body, headers=headers, **kw)

    jbps5._request = request


STEPS = {
    "jb-open": ("Getting your save", ["jb_backing_up", "jb_pulling", "jb_opening", "jb_opened"]),
    "patch": ("Saving your edits", ["patching", "encrypting", "importing", "ready_to_upload"]),
    "jb-push": ("Sending to PS5", ["jb_packing", "jb_pushing", "jb_pushed"]),
    "jb-send-file": ("Sending to PS5", ["jb_file_reading", "jb_backing_up", "jb_pushing", "jb_pushed"]),
}
WORDS = {
    "jb_backing_up": "backing up",
    "jb_pulling": "copying from PS5",
    "jb_opening": "opening",
    "patching": "applying changes",
    "encrypting": "encrypting",
    "importing": "finishing",
    "jb_packing": "packing",
    "jb_pushing": "uploading",
    "jb_file_reading": "checking save file",
}


def status():
    engine = sys.modules.get("app")
    job = getattr(engine, "JOB", None) if engine else None
    if not job or job.get("kind") not in STEPS:
        return "idle|0|0|"
    title, stages = STEPS[job["kind"]]
    key = "%s|" % job.get("id")
    if job.get("status") == "error":
        return "failed|%s0|%s did not finish. See the message on screen." % (key, title)
    if job.get("status") == "done":
        done = "Sent to your PS5 and verified" if job["kind"] in ("jb-push", "jb-send-file") else title + ": done"
        return "done|%s100|%s" % (key, done)
    stage = job.get("stage")
    step = stages.index(stage) if stage in stages else 0
    percent = 100 * step // len(stages)
    text = "%s: %s" % (title, WORDS.get(stage, "starting"))
    if stage == "jb_pushing" and upload["total"]:
        part = 100 * upload["sent"] // upload["total"]
        if part < 100:
            percent, text = part, "Uploading to PS5: %d%%" % part
        else:
            percent, text = -1, "PS5 is writing and checking the save. Don't close the app"
    seconds = int(time.time() - (job.get("stageSince") or time.time()))
    return "running|%s%d|%s (%ds)" % (key, percent, text, seconds)


def report():
    engine = sys.modules.get("app")
    job = getattr(engine, "JOB", {}) if engine else {}
    out = ["job=%s stage=%s" % (job.get("kind"), job.get("stage"))]
    names = {t.ident: t.name for t in threading.enumerate()}
    for ident, frame in sys._current_frames().items():
        if ident != threading.get_ident():
            out.append("--- " + names.get(ident, str(ident)))
            out.extend(l.rstrip() for l in traceback.format_stack(frame)[-6:])
    return "\n".join(out)

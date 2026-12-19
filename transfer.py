#!/usr/bin/env python3
"""Safe, owner-triggered EMAD panel database export/import.

The archive contains a consistent SQLite snapshot plus portable per-user side data.
Machine-specific secrets, node certificates, host/domain and location registrations are
intentionally excluded so a destination installation keeps its own identity.
"""
import hashlib
import io
import json
import os
import re
import shutil
import sqlite3
import stat
import sys
import tempfile
import time
import zipfile
from datetime import datetime, timezone

DATA = os.getenv("JINX_DATA", "/var/lib/pasarguard")
DB_PATH = os.path.join(DATA, "db.sqlite3")
PENDING_DIR = os.path.join(DATA, ".emad-restore-pending")
MAX_UPLOAD_BYTES = 256 * 1024 * 1024
MAX_UNPACKED_BYTES = 1024 * 1024 * 1024
MAX_FILES = 2048
FORMAT = "emad-panel-transfer"
SCHEMA = 1
_CLEANIP_NAME = re.compile(r"^[A-Za-z0-9_.-]{1,110}\.json$")


class TransferError(ValueError):
    pass


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _read_regular(path, limit=MAX_UNPACKED_BYTES):
    st = os.stat(path, follow_symlinks=False)
    if not stat.S_ISREG(st.st_mode) or st.st_size > limit:
        raise TransferError("فایل جانبی نامعتبر یا بیش از حد بزرگ است")
    with open(path, "rb") as f:
        return f.read(limit + 1)


def _sqlite_snapshot(destination, source_path=None):
    source_path = source_path or DB_PATH
    if not os.path.isfile(source_path):
        raise TransferError("فایل دیتابیس پنل پیدا نشد")
    src = sqlite3.connect(source_path, timeout=60)
    dst = sqlite3.connect(destination, timeout=60)
    try:
        src.execute("PRAGMA busy_timeout=60000")
        dst.execute("PRAGMA busy_timeout=60000")
        src.backup(dst, pages=2048, sleep=0.05)
        dst.commit()
        result = dst.execute("PRAGMA quick_check").fetchone()
        if not result or result[0] != "ok":
            raise TransferError("سلامت دیتابیس هنگام بکاپ تأیید نشد")
    finally:
        dst.close()
        src.close()


def _portable_side_files():
    files = {}
    seller = os.path.join(DATA, "seller_branding.json")
    if os.path.exists(seller):
        raw = _read_regular(seller, 10 * 1024 * 1024)
        try:
            json.loads(raw.decode("utf-8"))
        except Exception as exc:
            raise TransferError("فایل تنظیمات فروشنده معتبر نیست") from exc
        files["seller_branding.json"] = raw

    clean_dir = os.path.join(DATA, "cleanip")
    if os.path.isdir(clean_dir):
        for name in sorted(os.listdir(clean_dir)):
            if not _CLEANIP_NAME.fullmatch(name):
                continue
            path = os.path.join(clean_dir, name)
            if not os.path.isfile(path) or os.path.islink(path):
                continue
            raw = _read_regular(path, 30 * 1024 * 1024)
            try:
                json.loads(raw.decode("utf-8"))
            except Exception as exc:
                raise TransferError("یکی از فایل‌های تنظیمات آی‌پی معتبر نیست") from exc
            files["cleanip/" + name] = raw
    return files


def create_backup():
    """Return a ZIP archive with a transactionally consistent SQLite snapshot."""
    os.makedirs(DATA, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".emad-export-", dir=DATA) as tmp:
        db_copy = os.path.join(tmp, "db.sqlite3")
        _sqlite_snapshot(db_copy)
        if os.path.getsize(db_copy) > MAX_UNPACKED_BYTES:
            raise TransferError("حجم دیتابیس از سقف مجاز بکاپ بیشتر است")
        with open(db_copy, "rb") as f:
            db_bytes = f.read()

    payload = {"db.sqlite3": db_bytes}
    payload.update(_portable_side_files())
    manifest = {
        "format": FORMAT,
        "schema": SCHEMA,
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "files": sorted(payload),
        "sha256": {name: _sha(data) for name, data in payload.items()},
        "description": "EMAD panel data transfer archive",
    }
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for name, data in payload.items():
            zf.writestr(name, data)
        zf.writestr("manifest.json", json.dumps(manifest, ensure_ascii=False, separators=(",", ":")))
    result = out.getvalue()
    if len(result) > MAX_UPLOAD_BYTES:
        raise TransferError("حجم بکاپ از سقف مجاز بیشتر است")
    return result


def _allowed_name(name):
    if name in ("db.sqlite3", "seller_branding.json"):
        return True
    if name.startswith("cleanip/") and _CLEANIP_NAME.fullmatch(name[len("cleanip/"):]):
        return True
    return False


def _read_archive(blob):
    if not blob or len(blob) > MAX_UPLOAD_BYTES:
        raise TransferError("حجم فایل بکاپ نامعتبر یا بیش از حد مجاز است")
    try:
        zf = zipfile.ZipFile(io.BytesIO(blob), "r")
    except Exception as exc:
        raise TransferError("فایل انتخاب‌شده ZIP معتبر نیست") from exc

    with zf:
        infos = zf.infolist()
        if not infos or len(infos) > MAX_FILES:
            raise TransferError("تعداد فایل‌های داخل بکاپ نامعتبر است")
        seen = set()
        total = 0
        for info in infos:
            name = info.filename
            if name in seen or name.startswith("/") or "\\" in name or any(p in ("", ".", "..") for p in name.rstrip("/").split("/")):
                raise TransferError("مسیر یا نام تکراری/ناامن داخل فایل بکاپ پیدا شد")
            seen.add(name)
            mode = (info.external_attr >> 16) & 0o170000
            if mode == stat.S_IFLNK or info.flag_bits & 1:
                raise TransferError("فایل لینک‌شده یا رمزگذاری‌شده در بکاپ مجاز نیست")
            if name == "manifest.json":
                if info.file_size > 1024 * 1024 or info.is_dir():
                    raise TransferError("manifest فایل بکاپ بیش از حد بزرگ یا نامعتبر است")
                continue
            if not _allowed_name(name) or info.is_dir():
                raise TransferError("بکاپ شامل فایل ناشناخته است")
            total += info.file_size
            if info.file_size < 0 or total > MAX_UNPACKED_BYTES:
                raise TransferError("حجم بازشده‌ی بکاپ بیش از حد مجاز است")
            if info.file_size and info.compress_size == 0:
                raise TransferError("فشرده‌سازی فایل بکاپ نامعتبر است")
            if info.compress_size and info.file_size / info.compress_size > 2000:
                raise TransferError("نسبت فشرده‌سازی فایل بکاپ غیرعادی است")
        if "manifest.json" not in seen or "db.sqlite3" not in seen:
            raise TransferError("فایل بکاپ باید شامل دیتابیس و manifest باشد")
        if zf.testzip() is not None:
            raise TransferError("بخشی از فایل ZIP خراب است")
        try:
            manifest = json.loads(zf.read("manifest.json").decode("utf-8"))
        except Exception as exc:
            raise TransferError("manifest فایل بکاپ قابل خواندن نیست") from exc
        if not isinstance(manifest, dict) or manifest.get("format") != FORMAT or manifest.get("schema") != SCHEMA:
            raise TransferError("این فایل بکاپ متعلق به قالب انتقال EMAD یا نسخه‌ی سازگار نیست")
        listed = manifest.get("files")
        hashes = manifest.get("sha256")
        actual = seen - {"manifest.json"}
        if not isinstance(listed, list) or set(listed) != actual or not isinstance(hashes, dict):
            raise TransferError("فهرست فایل‌های بکاپ با محتوای ZIP هم‌خوانی ندارد")
        files = {}
        for name in actual:
            data = zf.read(name)
            if hashes.get(name) != _sha(data):
                raise TransferError("امضای سلامت یکی از فایل‌های بکاپ درست نیست")
            files[name] = data
    return manifest, files


def _validate_db(data, path):
    if not data.startswith(b"SQLite format 3\x00"):
        raise TransferError("فایل db.sqlite3 ساختار SQLite ندارد")
    with open(path, "wb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    try:
        con = sqlite3.connect("file:" + path + "?mode=ro", uri=True, timeout=30)
        try:
            check = con.execute("PRAGMA quick_check").fetchone()
            tables = con.execute("SELECT count(*) FROM sqlite_master WHERE type='table'").fetchone()[0]
            if not check or check[0] != "ok" or not tables:
                raise TransferError("سلامت یا ساختار دیتابیس بکاپ تأیید نشد")
        finally:
            con.close()
    except sqlite3.DatabaseError as exc:
        raise TransferError("دیتابیس داخل بکاپ خراب یا غیرقابل‌خواندن است") from exc


def stage_import(blob):
    """Validate fully, then atomically stage import for the next clean container start."""
    os.makedirs(DATA, exist_ok=True)
    if os.path.exists(PENDING_DIR):
        raise TransferError("یک عملیات انتقال قبلی هنوز در صف اجراست؛ سرویس را بررسی کن")
    manifest, files = _read_archive(blob)
    tmp = tempfile.mkdtemp(prefix=".emad-import-", dir=DATA)
    try:
        db_tmp = os.path.join(tmp, "db.sqlite3")
        _validate_db(files["db.sqlite3"], db_tmp)
        if "seller_branding.json" in files:
            try:
                json.loads(files["seller_branding.json"].decode("utf-8"))
            except Exception as exc:
                raise TransferError("فایل تنظیمات فروشنده در بکاپ معتبر نیست") from exc
        for name, data in files.items():
            if name == "db.sqlite3":
                continue
            target = os.path.join(tmp, *name.split("/"))
            os.makedirs(os.path.dirname(target), exist_ok=True)
            if name.startswith("cleanip/"):
                try:
                    json.loads(data.decode("utf-8"))
                except Exception as exc:
                    raise TransferError("یکی از فایل‌های آی‌پی داخل بکاپ معتبر نیست") from exc
            with open(target, "wb") as f:
                f.write(data)
                f.flush()
                os.fsync(f.fileno())
        with open(os.path.join(tmp, "manifest.json"), "w", encoding="utf-8") as f:
            json.dump(manifest, f, ensure_ascii=False, separators=(",", ":"))
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp, 0o700)
        for root, dirs, filenames in os.walk(tmp):
            os.chmod(root, 0o700)
            for filename in filenames:
                os.chmod(os.path.join(root, filename), 0o600)
        os.replace(tmp, PENDING_DIR)
    except Exception:
        shutil.rmtree(tmp, ignore_errors=True)
        raise
    return {"created_at": manifest.get("created_at", ""), "files": len(files), "size": sum(len(v) for v in files.values())}


def restore_pending():
    """Called once during container startup, before Alembic and the panel are launched."""
    if not os.path.isdir(PENDING_DIR):
        return False
    manifest_path = os.path.join(PENDING_DIR, "manifest.json")
    try:
        with open(manifest_path, "r", encoding="utf-8") as f:
            manifest = json.load(f)
        if manifest.get("format") != FORMAT or manifest.get("schema") != SCHEMA:
            raise TransferError("قالب بکاپ در صف بازیابی معتبر نیست")
        names = manifest.get("files") or []
        if "db.sqlite3" not in names:
            raise TransferError("دیتابیس در صف بازیابی پیدا نشد")
        for name in names:
            if not _allowed_name(name):
                raise TransferError("نام فایل در صف بازیابی نامعتبر است")
            path = os.path.join(PENDING_DIR, *name.split("/"))
            raw = _read_regular(path)
            if manifest.get("sha256", {}).get(name) != _sha(raw):
                raise TransferError("صحت فایل‌های صف بازیابی تأیید نشد")
        db_src = os.path.join(PENDING_DIR, "db.sqlite3")
        # Recheck the DB immediately before replacing the live one.
        con = sqlite3.connect("file:" + db_src + "?mode=ro", uri=True, timeout=30)
        try:
            check = con.execute("PRAGMA quick_check").fetchone()
            if not check or check[0] != "ok":
                raise TransferError("دیتابیس صف بازیابی خراب است")
        finally:
            con.close()

        stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        live_db = DB_PATH
        os.makedirs(DATA, exist_ok=True)
        # Prepare the incoming database before touching the destination's live file.
        incoming = live_db + ".incoming"
        shutil.copyfile(db_src, incoming)
        os.chmod(incoming, 0o600)
        # Preserve a consistent snapshot of the destination DB (including any WAL data).
        if os.path.isfile(live_db):
            rollback = live_db + ".before-import-" + stamp
            _sqlite_snapshot(rollback, source_path=live_db)
            os.chmod(rollback, 0o600)
        for suffix in ("-wal", "-shm"):
            try:
                os.remove(live_db + suffix)
            except FileNotFoundError:
                pass
        os.replace(incoming, live_db)
        # Tell bootstrap this is an existing owner database. Without these markers,
        # a fresh destination would reset the imported owner's password to admin/admin.
        for marker in (".owner_initialized", ".sukot_admin"):
            marker_path = os.path.join(DATA, marker)
            if not os.path.exists(marker_path):
                with open(marker_path, "w", encoding="utf-8") as f:
                    f.write(str(int(time.time())))
                os.chmod(marker_path, 0o600)

        # These side files are portable user/account settings. Node secrets, paths,
        # public domain, certificates and location registration remain destination-local.
        seller_src = os.path.join(PENDING_DIR, "seller_branding.json")
        seller_dst = os.path.join(DATA, "seller_branding.json")
        if os.path.isfile(seller_src):
            shutil.copyfile(seller_src, seller_dst)
            os.chmod(seller_dst, 0o600)
        else:
            try:
                os.remove(seller_dst)
            except FileNotFoundError:
                pass

        clean_src = os.path.join(PENDING_DIR, "cleanip")
        clean_dst = os.path.join(DATA, "cleanip")
        old_clean = clean_dst + ".before-import-" + stamp
        if os.path.isdir(clean_dst):
            os.replace(clean_dst, old_clean)
        if os.path.isdir(clean_src):
            os.replace(clean_src, clean_dst)
        else:
            os.makedirs(clean_dst, mode=0o700, exist_ok=True)
        shutil.rmtree(PENDING_DIR)
        print("[emad-transfer] database and portable account data restored; destination node identity kept", flush=True)
        return True
    except Exception as exc:
        print("[emad-transfer] restore failed; pending archive kept for recovery:", exc, flush=True)
        raise


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "restore":
        restore_pending()
    else:
        print("Usage: transfer.py restore")
        sys.exit(2)

"""Server Kopi Senja: menyajikan halaman dan menyimpan data ke Supabase (PostgreSQL)."""
import os, re, time, base64, datetime
from zoneinfo import ZoneInfo
from flask import Flask, jsonify, request, send_from_directory, Response
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__, static_folder="static")
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024
ORDER_DAYS = int(os.environ.get("ORDER_DAYS", "31"))   # pesanan lama tetap tersimpan, hanya tidak dimuat ke layar
TABEL = {"menu": ("menu_items", "foto"), "orders": ("orders", "bukti")}
DATA_URL = re.compile(r"^data:image/(jpeg|png);base64,[A-Za-z0-9+/=]+$")
_sb = None


def get_sb():
    """Klien Supabase dibuat sekali, memakai service role key (hanya di server)."""
    global _sb
    if _sb is None:
        from supabase import create_client
        url, key = os.environ.get("SUPABASE_URL"), os.environ.get("SUPABASE_SERVICE_KEY")
        if not url or not key:
            raise RuntimeError("Isi SUPABASE_URL dan SUPABASE_SERVICE_KEY di file .env")
        _sb = create_client(url, key)
    return _sb


@app.get("/")
def index():
    return send_from_directory("static", "index.html")


@app.get("/api/all")
def all_():
    sb = get_sb()
    batas = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=ORDER_DAYS)).isoformat()
    menu = sb.table("menu_items").select("id,data").execute().data
    pesanan = sb.table("orders").select("id,data").gte("dibuat_pada", batas).execute().data
    return jsonify(menu={r["id"]: r["data"] for r in menu}, orders={r["id"]: r["data"] for r in pesanan})


@app.put("/api/kv")
def put():
    b = request.get_json(silent=True) or {}
    k, v = str(b.get("k", "")), b.get("v")
    t, _, i = k.partition(":")
    if t not in TABEL or not i or len(i) > 60 or not isinstance(v, dict):
        return jsonify(error="permintaan tidak valid"), 400
    tabel, kolom = TABEL[t]
    row = {"id": i}
    gambar = v.get(kolom) or ""
    if gambar.startswith("data:"):          # gambar baru: simpan di kolom sendiri, di JSON cukup URL-nya
        if not DATA_URL.match(gambar):
            return jsonify(error="gambar tidak valid"), 400
        row[kolom] = gambar
        v[kolom] = f"/api/img/{t}/{i}?v={int(time.time())}"
    elif not gambar:
        row[kolom] = None                   # kalau sudah berupa URL, kolom dibiarkan seperti semula
    if t == "orders":
        try:
            tgl = float(v.get("tgl") or time.time() * 1000)
        except (TypeError, ValueError):
            return jsonify(error="tanggal tidak valid"), 400
        row.update(status=str(v.get("status", ""))[:30], kode=str(v.get("kode", ""))[:20],
                   dibuat_pada=datetime.datetime.fromtimestamp(tgl / 1000, datetime.timezone.utc).isoformat())
    row["data"] = v
    get_sb().table(tabel).upsert(row).execute()
    return jsonify(ok=1)


@app.get("/api/img/<t>/<i>")
def img(t, i):
    if t not in TABEL:
        return "", 404
    tabel, kolom = TABEL[t]
    r = get_sb().table(tabel).select(kolom).eq("id", i).execute().data
    s = (r[0][kolom] if r else None) or ""
    if not DATA_URL.match(s):
        return "", 404
    head, _, b64 = s.partition(",")
    return Response(base64.b64decode(b64), mimetype=head[5:head.index(";")],
                    headers={"Cache-Control": "private, max-age=86400"})


@app.post("/api/next")
def nxt():
    """Nomor pesanan berurutan, mulai dari 1 tiap hari (zona waktu kafe)."""
    d = datetime.datetime.now(ZoneInfo(os.environ.get("TZ_KAFE", "Asia/Jakarta"))).strftime("%Y%m%d")
    n = get_sb().rpc("next_order_no", {"p_d": d}).execute().data
    return jsonify(n=n, d=d)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))

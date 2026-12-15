# Kopi Senja: sistem pemesanan kafe (Flask + Supabase)

## 1. Siapkan Supabase
1. Buat proyek di supabase.com (gratis).
2. Buka **SQL Editor**, tempel isi `sql/001_skema.sql`, klik **Run**.
3. Buka **Project Settings > API**, salin **Project URL** dan **service_role key** (atau secret key).

## 2. Jalankan lokal
    python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env        # isi SUPABASE_URL dan SUPABASE_SERVICE_KEY
    python app.py               # buka http://localhost:5000

Saat pertama dibuka, 8 menu contoh otomatis masuk ke database.
Key service_role hanya untuk server. Jangan di-commit ke GitHub (`.env` sudah ada di `.gitignore`).

## 3. Alur uji
1. Buka `/#meja-07` (atau scan QR dari Admin > Meja dan QR Code), pilih menu, Checkout, Kirim Pesanan.
2. Staf: `/#login`. PIN demo: kasir 1111, barista 2222, admin 9999 (ubah di `CFG` dalam `static/index.html`).
3. Kasir: Konfirmasi pembayaran. Dapur: Mulai buat, Tandai siap, Sudah diantar.
4. Cek di Supabase > Table Editor: pesanan muncul di tabel `orders`.

## 4. GitHub
    git init && git add . && git commit -m "Kopi Senja: versi Supabase"
    git branch -M main
    git remote add origin https://github.com/USERNAME/kopi-senja.git
    git push -u origin main

## 5. Deploy (contoh Render)
Build command `pip install -r requirements.txt`, start command `gunicorn app:app`.
Isi Environment Variables: `SUPABASE_URL` dan `SUPABASE_SERVICE_KEY`.

## Sebelum dipakai publik
Login staf masih PIN di browser dan API belum memeriksa peran, jadi siapa pun yang tahu alamat API bisa mengubah data.
Gambar bukti transfer juga bisa dibuka lewat URL-nya. Langkah berikutnya: Supabase Auth untuk staf dan Storage privat untuk bukti.

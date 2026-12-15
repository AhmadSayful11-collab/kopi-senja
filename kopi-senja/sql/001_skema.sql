-- Jalankan di Supabase: SQL Editor > New query > tempel > Run.
create table if not exists menu_items (
  id text primary key,
  data jsonb not null,            -- nama, harga, stok, kategori, pilihan kustomisasi, dll.
  foto text                       -- foto menu (JPG/PNG) disimpan sebagai data URL
);
create table if not exists orders (
  id text primary key,            -- contoh: 20261215-KS-001
  kode text,                      -- contoh: KS-001 (mulai dari awal tiap hari)
  status text,                    -- menunggu_pembayaran, dibayar, diproses, siap, selesai, dibatalkan
  data jsonb not null,            -- item (harga disalin), total, metode bayar, riwayat status
  bukti text,                     -- bukti transfer
  dibuat_pada timestamptz not null default now()
);
create index if not exists orders_dibuat_idx on orders (dibuat_pada desc);
create index if not exists orders_status_idx on orders (status);

create table if not exists order_seq (d text primary key, n int not null);
create or replace function next_order_no(p_d text) returns int
language plpgsql as $$
declare r int;
begin
  insert into order_seq (d, n) values (p_d, 1)
  on conflict (d) do update set n = order_seq.n + 1
  returning n into r;
  return r;
end $$;
revoke execute on function next_order_no(text) from public, anon, authenticated;

-- RLS aktif tanpa policy: browser (anon key) tidak bisa membaca atau menulis.
-- Hanya server dengan service role key yang bisa mengakses.
alter table menu_items enable row level security;
alter table orders enable row level security;
alter table order_seq enable row level security;

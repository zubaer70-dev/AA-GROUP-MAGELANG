# Panduan Online 24 Jam & Muncul di Google — AA Group (TOKO_ONLINE)

1. **Hosting Permanen 24 Jam (Gratis / Berbayar)**:
   - Upload seluruh folder `TOKO_ONLINE` ke GitHub (atau hubungkan ke **Render.com** / **Railway.app**).
   - Atur **Name** layanan menjadi `aa-group` (nanti link otomatis menjadi `https://aa-group.onrender.com`).
   - Tambahkan Environment Variable: `TOKO_ADMIN_PIN=1234` (ganti dengan PIN pilihan Anda).
   - (Opsional) Jika punya domain sendiri (`aagroup.com`), sambungkan di menu *Custom Domains* Render/Railway.

2. **Daftarkan ke Google Search Console**:
   - Buka https://search.google.com/search-console dan login dengan akun Google Anda.
   - Pilih **URL Prefix** -> masukkan link permanen toko (misal `https://aa-group.onrender.com`).
   - Masukkan `sitemap.xml` pada menu **Sitemaps** (`https://aa-group.onrender.com/sitemap.xml`).
   - Klik **URL Inspection** -> **Request Indexing** agar Google segera mengindeks toko **AA Group**.

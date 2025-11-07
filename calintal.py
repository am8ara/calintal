from flask import Flask, render_template, request
import datetime
from datetime import timedelta, date
import locale

# --- Setup Locale Bahasa Indonesia (PENTING!) ---
# Ini harus dijalankan saat server start
try:
    locale.setlocale(locale.LC_TIME, 'id_ID.UTF-8')
except locale.Error:
    try:
        locale.setlocale(locale.LC_TIME, 'Indonesian_Indonesia.1252')
    except locale.Error:
        print("Peringatan: Locale 'id_ID' tidak ditemukan. Menggunakan default.")

# --- Inisialisasi Aplikasi Flask ---
app = Flask(__name__)


# --- FUNGSI LOGIKA INTI (Diambil dari skrip Anda) ---
# Fungsi ini murni Python, tidak ada Tkinter.
def hitung_izin_tinggal(tanggal_awal_obj):
    """
    Menerima objek datetime.date dan mengembalikan dictionary
    yang berisi hasil kalkulasi.
    """
    hasil = {}
    durations = [30, 60, 120, 180]
    format_tgl = "%A, %d %B %Y" # Format tanggal panjang
    
    # 1. Simpan tanggal awal yang sudah diformat
    try:
        hasil['awal'] = tanggal_awal_obj.strftime(format_tgl)
    except Exception:
        # Fallback jika locale gagal
        hasil['awal'] = tanggal_awal_obj.strftime("%d-%m-%Y")
    
    # 2. Hitung dan format semua tanggal di masa depan
    perkiraan_list = []
    for dur in durations:
        days_to_add = dur - 1
        future_date = tanggal_awal_obj + timedelta(days=days_to_add)
        
        try:
            formatted_future = future_date.strftime(format_tgl)
        except Exception:
            formatted_future = future_date.strftime("%d-%m-%Y")
            
        perkiraan_list.append((dur, formatted_future))
    
    hasil['perkiraan'] = perkiraan_list
    return hasil


# --- ROUTE (Halaman Web) ---
# Ini adalah fungsi yang menangani apa yang dilihat pengguna
@app.route('/', methods=['GET', 'POST'])
def index():
    # Siapkan variabel untuk dikirim ke HTML
    hasil_kalkulasi = None
    
    # Jika pengguna mengklik tombol "Hitung" (mengirim form POST)
    if request.method == 'POST':
        # 1. Ambil data tanggal dari form HTML
        # Format dari <input type="date"> adalah 'YYYY-MM-DD'
        tanggal_str = request.form['tanggal_masuk']
        
        try:
            # 2. Konversi string ke objek datetime.date
            tanggal_awal_obj = datetime.datetime.strptime(tanggal_str, '%Y-%m-%d').date()
            
            # 3. Panggil fungsi logika inti Anda
            hasil_kalkulasi = hitung_izin_tinggal(tanggal_awal_obj)

        except ValueError:
            # Jika tanggal kosong atau formatnya salah
            hasil_kalkulasi = {'error': 'Format tanggal tidak valid. Mohon pilih tanggal.'}
        except Exception as e:
            hasil_kalkulasi = {'error': f'Terjadi error: {e}'}
            
    # 4. Tampilkan halaman 'index.html'
    # Jika metodenya 'GET' (baru dibuka), hasil_kalkulasi akan None
    # Jika 'POST', hasil_kalkulasi akan berisi data atau error
    return render_template('index.html', hasil=hasil_kalkulasi)
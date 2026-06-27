import importlib.util
import os
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.config import get_connection

konversi_path = Path(__file__).resolve().parents[1] / "services" / "konversi_bobot.py"
spec = importlib.util.spec_from_file_location("konversi_bobot", konversi_path)
if spec is None or spec.loader is None:
    raise ImportError(f"Cannot load module from {konversi_path}")
konversi_bobot = importlib.util.module_from_spec(spec)
spec.loader.exec_module(konversi_bobot)
rata_rata_perkembangan = konversi_bobot.rata_rata_perkembangan

st.set_page_config(page_title="Data Mahasiswa", layout="wide")

PARTISIPASI_KELAS_OPTIONS = {
    "Sangat Aktif": 5,
    "Aktif": 4,
    "Cukup Aktif": 3,
    "Kurang Aktif": 2,
    "Tidak Aktif": 1,
}

PARTISIPASI_KELAS_LABELS = list(PARTISIPASI_KELAS_OPTIONS.keys())


def format_partisipasi_kelas(value):
    mapping = {
        5: "Sangat Aktif",
        4: "Aktif",
        3: "Cukup Aktif",
        2: "Kurang Aktif",
        1: "Tidak Aktif",
    }
    try:
        return mapping.get(int(float(value)), str(value))
    except (TypeError, ValueError):
        return str(value)

# Custom styling
st.markdown("""
<style>
    .header-title {
        text-align: center;
        padding: 20px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 15px;
        color: white;
        margin-bottom: 30px;
    }
    .metric-card {
        background: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        border-left: 4px solid #667eea;
    }
    .success-box {
        background: #d4edda;
        padding: 12px;
        border-radius: 8px;
        border-left: 4px solid #28a745;
    }
    .form-section {
        background: #f9f9f9;
        padding: 25px;
        border-radius: 12px;
        border: 1px solid #e0e0e0;
        margin-bottom: 20px;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="header-title"><h1>📊 Data Mahasiswa</h1><p>Kelola data calon penerima beasiswa</p></div>', unsafe_allow_html=True)

conn = get_connection()

# Initialize session state
if "show_edit_form" not in st.session_state:
    st.session_state.show_edit_form = False
if "selected_mahasiswa_nim" not in st.session_state:
    st.session_state.selected_mahasiswa_nim = None

# ============ SECTION 1: TAMBAH DATA MAHASISWA ============
with st.expander("➕ Tambah Data Mahasiswa Baru", expanded=True):
    st.markdown('<div class="form-section">', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        nim = st.text_input("🆔 NIM", key="add_nim", placeholder="Contoh: 23801092")
        nama = st.text_input("👤 Nama Mahasiswa", key="add_nama", placeholder="Contoh: Graham")
        prodi = st.text_input("🎓 Program Studi", key="add_prodi", placeholder="Contoh: Teknik Elektro")
        
        ipk = st.number_input(
            "📚 IPK",
            min_value=0.0,
            max_value=4.0,
            step=0.01,
            key="add_ipk",
            help="Nilai IPK dari 0.00 hingga 4.00"
        )
    
    with col2:
        kehadiran_input = st.number_input(
            "📅 Kehadiran (1-14)",
            min_value=1,
            max_value=14,
            step=1,
            key="add_kehadiran",
            help="Jumlah pertemuan hadir dalam satu periode (1 sampai 14)"
        )
        kehadiran = round((kehadiran_input / 14.0) * 100, 2)
        penyelesaian_tugas = st.selectbox(
            "📝 Penyelesaian Tugas",
            options=[1, 2, 3, 4, 5],
            key="add_penyelesaian_tugas",
            help="Pilih skor penyelesaian tugas mahasiswa dari 1 sampai 5"
        )
        partisipasi_label = st.selectbox(
            "🤝 Partisipasi Kelas",
            options=PARTISIPASI_KELAS_LABELS,
            key="add_partisipasi_kelas",
            help="Pilih tingkat partisipasi mahasiswa di kelas"
        )
        partisipasi_kelas = PARTISIPASI_KELAS_OPTIONS[partisipasi_label]
        uts = st.number_input(
            "📘 Nilai UTS",
            min_value=0.0,
            max_value=100.0,
            step=0.01,
            key="add_uts",
            help="Masukkan nilai UTS mahasiswa"
        )
        uas = st.number_input(
            "📗 Nilai UAS",
            min_value=0.0,
            max_value=100.0,
            step=0.01,
            key="add_uas",
            help="Masukkan nilai UAS mahasiswa"
        )
        perkembangan_nilai = rata_rata_perkembangan(uts, uas)
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    if st.button("✅ Simpan Data", use_container_width=True, type="primary", key="add_simpan"):
        if not nim or not nama or not prodi:
            st.error("❌ NIM, Nama, dan Program Studi wajib diisi.")
        else:
            cur = conn.cursor()
            sql = """
            INSERT INTO mahasiswa
            (
                nim,
                nama,
                prodi,
                ipk,
                kehadiran,
                penyelesaian_tugas,
                partisipasi_kelas,
                perkembangan_nilai
            )
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
            """

            data = (
                nim,
                nama,
                prodi,
                ipk,
                kehadiran,
                penyelesaian_tugas,
                partisipasi_kelas,
                perkembangan_nilai
            )

            try:
                cur.execute(sql, data)
                conn.commit()
                st.success(f"✅ Data mahasiswa {nama} berhasil disimpan!")
            except Exception as e:
                st.error(f"❌ Gagal menyimpan data: {e}")

st.divider()

# ============ SECTION 2: DAFTAR MAHASISWA ============
st.subheader("📋 Daftar Mahasiswa")

# Load data mahasiswa
query = "SELECT * FROM mahasiswa ORDER BY nama"
df = pd.read_sql(query, conn)

# Statistik Ringkas
if not df.empty:
    col_stat1, col_stat2, col_stat3, col_stat4 = st.columns(4)
    with col_stat1:
        st.metric("👥 Total Mahasiswa", len(df))
    with col_stat2:
        avg_ipk = df['ipk'].mean()
        st.metric("📚 Rata-rata IPK", f"{avg_ipk:.2f}")
    with col_stat3:
        avg_kehadiran = df['kehadiran'].mean()
        st.metric("📅 Rata-rata Kehadiran", f"{avg_kehadiran:.2f}%")
    with col_stat4:
        avg_penyelesaian = df['penyelesaian_tugas'].mean()
        st.metric("📝 Rata-rata Penyelesaian", f"{avg_penyelesaian:.2f}%")
    
    st.divider()

if df.empty:
    st.warning("⚠️ Belum ada data mahasiswa. Silakan tambahkan data terlebih dahulu.")
else:
    # Display tabel dengan styling
    df_display = df.copy()
    for column in [
        'ipk',
        'kehadiran',
        'penyelesaian_tugas',
        'perkembangan_nilai'
    ]:
        df_display[column] = df_display[column].apply(lambda x: f"{x:.2f}")

    df_display['partisipasi_kelas'] = df_display['partisipasi_kelas'].apply(format_partisipasi_kelas)
    
    st.dataframe(
        df_display,
        use_container_width=True,
        hide_index=True,
        column_config={
            "nim": st.column_config.TextColumn("🆔 NIM", width="small"),
            "nama": st.column_config.TextColumn("👤 Nama"),
            "prodi": st.column_config.TextColumn("🎓 Program Studi"),
            "ipk": st.column_config.TextColumn("📚 IPK", width="small"),
            "kehadiran": st.column_config.TextColumn("📅 Kehadiran", width="small"),
            "penyelesaian_tugas": st.column_config.TextColumn("📝 Penyelesaian Tugas", width="small"),
            "partisipasi_kelas": st.column_config.TextColumn("🤝 Partisipasi Kelas", width="small"),
            "perkembangan_nilai": st.column_config.TextColumn("📈 Perkembangan Nilai", width="small"),
        }
    )
    
    st.divider()
    
    # ============ SECTION 3: EDIT / HAPUS DATA ============
    st.subheader("✏️ Edit atau Hapus Data")

    df = df.set_index("nim", drop=False)
    mahasiswa_options = [""] + df.index.tolist()
    
    def on_mahasiswa_selected():
        selected = st.session_state.select_mahasiswa
        if selected:
            st.session_state.selected_mahasiswa_nim = selected
            st.session_state.show_edit_form = True
        else:
            st.session_state.show_edit_form = False
    
    st.selectbox(
        "🔍 Pilih Mahasiswa untuk Edit/Hapus",
        options=mahasiswa_options,
        format_func=lambda x: f"{x} - {df.at[x, 'nama']}" if x else "-- Pilih mahasiswa --",
        key="select_mahasiswa",
        on_change=on_mahasiswa_selected
    )

    if st.session_state.show_edit_form and st.session_state.selected_mahasiswa_nim:
        selected_nim = st.session_state.selected_mahasiswa_nim
        selected_record = df.loc[selected_nim]

        st.markdown(f'<div class="form-section">', unsafe_allow_html=True)
        st.subheader(f"✏️ Edit Data: {selected_record['nama']}")
        
        with st.form("edit_mahasiswa_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                edit_nim = st.text_input("🆔 NIM", value=selected_record["nim"], key="edit_nim")
                edit_nama = st.text_input("👤 Nama Mahasiswa", value=selected_record["nama"], key="edit_nama")
                edit_prodi = st.text_input("🎓 Program Studi", value=selected_record["prodi"], key="edit_prodi")
                
                edit_ipk = st.number_input(
                    "📚 IPK",
                    min_value=0.0,
                    max_value=4.0,
                    step=0.01,
                    value=float(selected_record["ipk"]),
                    key="edit_ipk"
                )
            
            with col2:
                edit_kehadiran_input = st.number_input(
                    "📅 Kehadiran (1-14)",
                    min_value=1,
                    max_value=14,
                    step=1,
                    value=min(max(round(float(selected_record["kehadiran"]) / 100 * 14), 1), 14),
                    key="edit_kehadiran"
                )
                edit_kehadiran = round((edit_kehadiran_input / 14.0) * 100, 2)
                edit_penyelesaian_tugas = st.selectbox(
                    "📝 Penyelesaian Tugas",
                    options=[1, 2, 3, 4, 5],
                    index=int(float(selected_record["penyelesaian_tugas"])) - 1 if 1 <= int(float(selected_record["penyelesaian_tugas"])) <= 5 else 0,
                    key="edit_penyelesaian_tugas"
                )
                default_partisipasi_label = next(
                    (
                        label for label, value in PARTISIPASI_KELAS_OPTIONS.items()
                        if value == int(float(selected_record["partisipasi_kelas"]))
                    ),
                    "Sangat Aktif"
                )
                edit_partisipasi_label = st.selectbox(
                    "🤝 Partisipasi Kelas",
                    options=PARTISIPASI_KELAS_LABELS,
                    index=PARTISIPASI_KELAS_LABELS.index(default_partisipasi_label),
                    key="edit_partisipasi_kelas"
                )
                edit_partisipasi_kelas = PARTISIPASI_KELAS_OPTIONS[edit_partisipasi_label]
                edit_uts = st.number_input(
                    "📘 Nilai UTS",
                    min_value=0.0,
                    max_value=100.0,
                    step=0.01,
                    value=float(selected_record["perkembangan_nilai"]),
                    key="edit_uts"
                )
                edit_uas = st.number_input(
                    "📗 Nilai UAS",
                    min_value=0.0,
                    max_value=100.0,
                    step=0.01,
                    value=float(selected_record["perkembangan_nilai"]),
                    key="edit_uas"
                )
                edit_perkembangan_nilai = rata_rata_perkembangan(edit_uts, edit_uas)

            col_btn1, col_btn2, col_btn3 = st.columns(3)
            with col_btn1:
                update_button = st.form_submit_button("✏️ Perbarui", use_container_width=True, type="primary")
            with col_btn2:
                delete_button = st.form_submit_button("🗑️ Hapus", use_container_width=True, type="secondary")
            with col_btn3:
                cancel_button = st.form_submit_button("❌ Batal", use_container_width=True, type="secondary")

        st.markdown('</div>', unsafe_allow_html=True)

        if update_button:
            if not edit_nim or not edit_nama or not edit_prodi:
                st.error("❌ NIM, Nama, dan Program Studi wajib diisi.")
            else:
                cur = conn.cursor()
                try:
                    if edit_nim != selected_nim:
                        cur.execute(
                            "UPDATE hasil_saw SET nim=%s WHERE nim=%s",
                            (edit_nim, selected_nim)
                        )
                        cur.execute(
                            "UPDATE nilai_kriteria SET nim=%s WHERE nim=%s",
                            (edit_nim, selected_nim)
                        )

                    sql = """
                    UPDATE mahasiswa
                    SET nim=%s,
                        nama=%s,
                        prodi=%s,
                        ipk=%s,
                        kehadiran=%s,
                        penyelesaian_tugas=%s,
                        partisipasi_kelas=%s,
                        perkembangan_nilai=%s
                    WHERE nim=%s
                    """
                    data = (
                        edit_nim,
                        edit_nama,
                        edit_prodi,
                        edit_ipk,
                        edit_kehadiran,
                        edit_penyelesaian_tugas,
                        edit_partisipasi_kelas,
                        edit_perkembangan_nilai,
                        selected_nim
                    )
                    cur.execute(sql, data)
                    conn.commit()
                    st.success(f"✅ Data {edit_nama} berhasil diperbarui!")
                    st.session_state.show_edit_form = False
                    st.session_state.selected_mahasiswa_nim = None
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ Gagal memperbarui data: {e}")

        if delete_button:
            cur = conn.cursor()
            try:
                cur.execute("DELETE FROM hasil_saw WHERE nim=%s", (selected_nim,))
                cur.execute("DELETE FROM nilai_kriteria WHERE nim=%s", (selected_nim,))
                cur.execute("DELETE FROM mahasiswa WHERE nim=%s", (selected_nim,))
                conn.commit()
                st.success(f"✅ Data {selected_record['nama']} berhasil dihapus!")
                st.session_state.show_edit_form = False
                st.session_state.selected_mahasiswa_nim = None
                st.rerun()
            except Exception as e:
                st.error(f"❌ Gagal menghapus data: {e}")

        if cancel_button:
            st.session_state.show_edit_form = False
            st.session_state.selected_mahasiswa_nim = None
            st.rerun()
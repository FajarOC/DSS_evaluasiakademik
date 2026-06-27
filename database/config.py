import mysql.connector

# ==========================
# KONFIGURASI DATABASE
# ==========================

HOST = "localhost"
USER = "root"
PASSWORD = ""
DATABASE = "db_evaluasi"


# ==========================
# KONEKSI DATABASE
# ==========================

def get_connection():
    return mysql.connector.connect(
        host=HOST,
        user=USER,
        password=PASSWORD,
        database=DATABASE
    )


# ==========================
# INISIALISASI DATABASE
# ==========================

def initialize_database():

    try:

        # Membuat database jika belum ada
        conn = mysql.connector.connect(
            host=HOST,
            user=USER,
            password=PASSWORD
        )

        cursor = conn.cursor()

        cursor.execute(
            f"CREATE DATABASE IF NOT EXISTS {DATABASE}"
        )

        cursor.close()
        conn.close()

        # Koneksi ke database
        conn = get_connection()
        cursor = conn.cursor()

        # ==========================
        # TABEL MAHASISWA
        # ==========================

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS mahasiswa (
            nim VARCHAR(20) PRIMARY KEY,
            nama VARCHAR(100) NOT NULL,
            prodi VARCHAR(100) NOT NULL,
            ipk DECIMAL(3,2) NOT NULL,
            kehadiran DECIMAL(5,2) NOT NULL,
            penyelesaian_tugas DECIMAL(5,2) NOT NULL,
            partisipasi_kelas DECIMAL(5,2) NOT NULL,
            perkembangan_nilai DECIMAL(5,2) NOT NULL
        )
        """)

        # ==========================
        # TABEL NILAI KRITERIA
        # ==========================

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS nilai_kriteria (
            id_nilai INT AUTO_INCREMENT PRIMARY KEY,
            nim VARCHAR(20) NOT NULL,
            nilai_ipk INT NOT NULL,
            nilai_kehadiran INT NOT NULL,
            nilai_tugas INT NOT NULL,
            nilai_partisipasi INT NOT NULL,
            nilai_perkembangan INT NOT NULL,

            CONSTRAINT fk_nilai_mahasiswa
            FOREIGN KEY (nim)
            REFERENCES mahasiswa(nim)
            ON DELETE CASCADE
            ON UPDATE CASCADE
        )
        """)

        # ==========================
        # TABEL HASIL SAW
        # ==========================

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS hasil_saw (
            id_hasil INT AUTO_INCREMENT PRIMARY KEY,

            nim VARCHAR(20) NOT NULL,

            total_skor DECIMAL(10,4) NOT NULL,
            ranking_ke INT NOT NULL,
            kategori VARCHAR(30) NOT NULL,

            CONSTRAINT fk_hasil_mahasiswa
            FOREIGN KEY (nim)
            REFERENCES mahasiswa(nim)
            ON DELETE CASCADE
            ON UPDATE CASCADE
        )
        """)

        # Pastikan kolom status_acc dan kategori ada ketika database sudah dibuat sebelumnya
        cursor.execute("SHOW COLUMNS FROM hasil_saw LIKE 'status_acc'")
        if cursor.fetchone() is None:
            cursor.execute("ALTER TABLE hasil_saw ADD COLUMN status_acc INT NOT NULL DEFAULT 0 AFTER ranking_ke")

        cursor.execute("SHOW COLUMNS FROM hasil_saw LIKE 'kategori'")
        if cursor.fetchone() is None:
            cursor.execute("ALTER TABLE hasil_saw ADD COLUMN kategori VARCHAR(30) NOT NULL DEFAULT '' AFTER status_acc")

        conn.commit()

        cursor.close()
        conn.close()

        print("Database berhasil diinisialisasi.")

    except Exception as e:
        print(f"Error database: {e}")
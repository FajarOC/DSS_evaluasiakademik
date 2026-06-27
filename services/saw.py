import pandas as pd
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.config import get_connection

from services.konversi_bobot import (
    bobot_ipk,
    bobot_kehadiran,
    bobot_tugas,
    bobot_partisipasi,
    bobot_perkembangan
)


def hitung_saw():

    conn = get_connection()
    cur = conn.cursor()

    # Hapus data lama
    cur.execute("DELETE FROM nilai_kriteria")
    cur.execute("DELETE FROM hasil_saw")
    conn.commit()

    # Ambil data mahasiswa
    query = """
    SELECT
        nim,
        ipk,
        kehadiran,
        penyelesaian_tugas,
        partisipasi_kelas,
        perkembangan_nilai
    FROM mahasiswa
    """

    df = pd.read_sql(query, conn)

    if df.empty:
        cur.close()
        conn.close()
        return

    # ==========================
    # KONVERSI BOBOT
    # ==========================

    df["nilai_ipk"] = df["ipk"].apply(bobot_ipk)
    df["nilai_kehadiran"] = df["kehadiran"].apply(bobot_kehadiran)
    df["nilai_tugas"] = df["penyelesaian_tugas"].apply(bobot_tugas)
    df["nilai_partisipasi"] = df["partisipasi_kelas"].apply(bobot_partisipasi)
    df["nilai_perkembangan"] = df["perkembangan_nilai"].apply(bobot_perkembangan)

    # Simpan ke tabel nilai_kriteria
    for _, row in df.iterrows():

        sql = """
        INSERT INTO nilai_kriteria
        (
            nim,
            nilai_ipk,
            nilai_kehadiran,
            nilai_tugas,
            nilai_partisipasi,
            nilai_perkembangan
        )
        VALUES (%s,%s,%s,%s,%s,%s)
        """

        data = (
            row["nim"],
            int(row["nilai_ipk"]),
            int(row["nilai_kehadiran"]),
            int(row["nilai_tugas"]),
            int(row["nilai_partisipasi"]),
            int(row["nilai_perkembangan"])
        )

        cur.execute(sql, data)

    conn.commit()

    # ==========================
    # NORMALISASI SAW
    # ==========================

    kriteria = [
        "nilai_ipk",
        "nilai_kehadiran",
        "nilai_tugas",
        "nilai_partisipasi",
        "nilai_perkembangan"
    ]

    matriks = df[kriteria].copy()
    normalisasi = pd.DataFrame()

    normalisasi["ipk"] = matriks["nilai_ipk"] / matriks["nilai_ipk"].max()
    normalisasi["kehadiran"] = matriks["nilai_kehadiran"] / matriks["nilai_kehadiran"].max()
    normalisasi["tugas"] = matriks["nilai_tugas"] / matriks["nilai_tugas"].max()
    normalisasi["partisipasi"] = matriks["nilai_partisipasi"] / matriks["nilai_partisipasi"].max()
    normalisasi["perkembangan"] = matriks["nilai_perkembangan"] / matriks["nilai_perkembangan"].max()

    # ==========================
    # BOBOT KRITERIA
    # ==========================

    bobot = {
        "ipk": 0.30,
        "kehadiran": 0.25,
        "tugas": 0.15,
        "partisipasi": 0.15,
        "perkembangan": 0.15
    }

    # ==========================
    # HITUNG TOTAL SKOR
    # ==========================

    df["total_skor"] = (
        normalisasi["ipk"] * bobot["ipk"]
        + normalisasi["kehadiran"] * bobot["kehadiran"]
        + normalisasi["tugas"] * bobot["tugas"]
        + normalisasi["partisipasi"] * bobot["partisipasi"]
        + normalisasi["perkembangan"] * bobot["perkembangan"]
    )

    df = df.sort_values(by="total_skor", ascending=False)
    df["ranking_ke"] = range(1, len(df) + 1)

    def status(rank):
        return 1 if rank <= 3 else 0

    def kategori(score):
        if score >= 0.80:
            return "Sangat Baik"
        elif score >= 0.65:
            return "Baik"
        elif score >= 0.50:
            return "Cukup"
        else:
            return "Kurang"

    df["status_acc"] = df["ranking_ke"].apply(status)
    df["kategori"] = df["total_skor"].apply(kategori)

    # ==========================
    # SIMPAN HASIL SAW
    # ==========================

    for _, row in df.iterrows():

        sql = """
        INSERT INTO hasil_saw
        (
            nim,
            total_skor,
            ranking_ke,
            status_acc,
            kategori
        )
        VALUES (%s,%s,%s,%s,%s)
        """

        data = (
            row["nim"],
            float(row["total_skor"]),
            int(row["ranking_ke"]),
            int(row["status_acc"]),
            row["kategori"]
        )

        cur.execute(sql, data)

    conn.commit()
    cur.close()
    conn.close()

import unittest

from services.konversi_bobot import bobot_partisipasi, rata_rata_perkembangan, bobot_perkembangan


class TestKonversiBobot(unittest.TestCase):
    def test_bobot_partisipasi_berdasarkan_pilihan_kategori(self):
        self.assertEqual(bobot_partisipasi(5), 5)
        self.assertEqual(bobot_partisipasi(4), 4)
        self.assertEqual(bobot_partisipasi(3), 3)
        self.assertEqual(bobot_partisipasi(2), 2)
        self.assertEqual(bobot_partisipasi(1), 1)

    def test_rata_rata_perkembangan_menggunakan_uts_dan_uas(self):
        rata = rata_rata_perkembangan(80, 90)
        self.assertEqual(rata, 85.0)
        self.assertEqual(bobot_perkembangan(rata), 4)


if __name__ == "__main__":
    unittest.main()

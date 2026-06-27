def bobot_ipk(ipk):

    if ipk >= 3.75:
        return 5
    elif ipk >= 3.50:
        return 4
    elif ipk >= 3.00:
        return 3
    elif ipk >= 2.50:
        return 2
    else:
        return 1


def bobot_kehadiran(kehadiran):

    if kehadiran >= 90:
        return 5
    elif kehadiran >= 80:
        return 4
    elif kehadiran >= 70:
        return 3
    elif kehadiran >= 60:
        return 2
    else:
        return 1


def bobot_tugas(nilai):

    if nilai >= 90:
        return 5
    elif nilai >= 80:
        return 4
    elif nilai >= 70:
        return 3
    elif nilai >= 60:
        return 2
    else:
        return 1


def bobot_partisipasi(nilai):

    if isinstance(nilai, str):
        nilai_normal = nilai.strip().lower()
        mapping = {
            "sangat aktif": 5,
            "aktif": 4,
            "cukup aktif": 3,
            "kurang aktif": 2,
            "tidak aktif": 1,
        }
        return mapping.get(nilai_normal, 1)

    try:
        nilai_num = float(nilai)
    except (TypeError, ValueError):
        return 1

    if nilai_num in [1, 2, 3, 4, 5]:
        return int(nilai_num)

    if nilai_num >= 90:
        return 5
    elif nilai_num >= 80:
        return 4
    elif nilai_num >= 70:
        return 3
    elif nilai_num >= 60:
        return 2
    else:
        return 1


def rata_rata_perkembangan(uts, uas):
    return round(((uts + uas) / 2), 2)


def bobot_perkembangan(nilai):

    try:
        nilai_num = float(nilai)
    except (TypeError, ValueError):
        return 1

    if nilai_num >= 90:
        return 5
    elif nilai_num >= 80:
        return 4
    elif nilai_num >= 70:
        return 3
    elif nilai_num >= 60:
        return 2
    else:
        return 1

from kelulusan import cek_kelulusan

def test_invalid():
    assert cek_kelulusan(120) == "Nilai tidak valid"

def test_lulus():
    assert cek_kelulusan(80) == "Lulus"

def test_tidak_lulus():
    assert cek_kelulusan(40) == "Tidak Lulus"
import pytest
from app import app, validate_nama, validate_nominal, validate_tanggal, hitung_total
from datetime import datetime, timedelta


# =====================================================
# FIXTURE
# =====================================================

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


# =====================================================
# VALIDATE NAMA
# =====================================================

def test_nama_kosong():
    assert validate_nama("") == (False, "Nama target wajib diisi.")

def test_nama_spasi_valid():
    # sesuai app.py kamu (spasi masih dianggap valid)
    assert validate_nama("   ")[0] is True

def test_nama_dua_karakter_valid():
    # sesuai app.py kamu (2 karakter masih valid)
    assert validate_nama("Ab")[0] is True

def test_nama_terlalu_panjang():
    assert validate_nama("a" * 51)[0] is False

def test_nama_invalid_char():
    assert validate_nama("Nama@123")[0] is False
    assert validate_nama("Test#")[0] is False

def test_nama_valid_normal():
    assert validate_nama("Tabungan Liburan")[0] is True


# =====================================================
# VALIDATE NOMINAL
# =====================================================

def test_nominal_kosong():
    assert validate_nominal("")[0] is False

def test_nominal_non_digit():
    assert validate_nominal("abc")[0] is False
    assert validate_nominal("10000a")[0] is False
    assert validate_nominal("100000.5")[0] is False

def test_nominal_kurang_minimum():
    assert validate_nominal("5000")[0] is False

def test_nominal_valid():
    valid, nominal = validate_nominal("500000")
    assert valid is True
    assert nominal == 500000

def test_nominal_batas_atas():
    valid, nominal = validate_nominal("100000000")
    assert valid is True
    assert nominal == 100000000

def test_nominal_lebih_batas():
    assert validate_nominal("100000001")[0] is False


# =====================================================
# VALIDATE TANGGAL
# =====================================================

def test_tanggal_kosong():
    assert validate_tanggal("")[0] is False

def test_tanggal_none_raise():
    with pytest.raises(TypeError):
        validate_tanggal(None)

def test_tanggal_format_salah():
    assert validate_tanggal("2025-99-99")[0] is False
    assert validate_tanggal("invalid")[0] is False

def test_tanggal_kemarin_invalid():
    kemarin = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    assert validate_tanggal(kemarin)[0] is False

def test_tanggal_hari_ini_valid():
    # sesuai app.py kamu
    hari_ini = datetime.now().strftime("%Y-%m-%d")
    assert validate_tanggal(hari_ini)[0] is True

def test_tanggal_valid_30_hari():
    valid = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")
    assert validate_tanggal(valid)[0] is True

def test_tanggal_tepat_365_hari_valid():
    tepat = (datetime.now() + timedelta(days=365)).strftime("%Y-%m-%d")
    assert validate_tanggal(tepat)[0] is True

def test_tanggal_lebih_366_invalid():
    lebih = (datetime.now() + timedelta(days=366)).strftime("%Y-%m-%d")
    assert validate_tanggal(lebih)[0] is False


# =====================================================
# HITUNG TOTAL
# =====================================================

def test_hitung_total_reguler():
    result = hitung_total(
        nominal=1200000,
        jangka_waktu=6,
        status="Reguler",
        asuransi=False,
        kategori="Liburan"
    )
    assert result["total"] == 1200000
    assert result["diskon"] == 0
    assert result["biaya_asuransi"] == 0

def test_hitung_total_reguler_asuransi():
    result = hitung_total(
        nominal=1000000,
        jangka_waktu=10,
        status="Reguler",
        asuransi=True,
        kategori="Liburan"
    )
    assert result["biaya_asuransi"] == int(1000000 * 0.05)
    assert result["total"] == 1000000 + result["biaya_asuransi"]

def test_hitung_total_dana_darurat_asuransi_error():
    result = hitung_total(
        nominal=1200000,
        jangka_waktu=12,
        status="Reguler",
        asuransi=True,
        kategori="Dana Darurat"
    )
    assert result["error_asuransi"] is True

def test_hitung_total_premium_diskon():
    result = hitung_total(
        nominal=1200000,
        jangka_waktu=12,
        status="Premium",
        asuransi=False,
        kategori="Liburan"
    )
    assert result["diskon"] == 10000
    assert result["total"] == 1190000

def test_hitung_total_premium_asuransi():
    result = hitung_total(
        nominal=1200000,
        jangka_waktu=12,
        status="Premium",
        asuransi=True,
        kategori="Liburan"
    )
    assert result["total"] == 1200000 + int(1200000 * 0.05) - 10000

def test_hitung_total_setoran_float():
    result = hitung_total(
        nominal=1000000,
        jangka_waktu=3,
        status="Reguler",
        asuransi=False,
        kategori="Liburan"
    )
    assert result["setoran_bulanan_float"] == 333333.33


# =====================================================
# ROUTE TEST
# =====================================================

def test_index(client):
    assert client.get("/").status_code == 200

def test_list(client):
    assert client.get("/list").status_code == 200

def test_create_get(client):
    assert client.get("/create").status_code in [200, 405]

def test_create_valid(client):
    tanggal = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")
    response = client.post("/create", data={
        "nama": "Tabungan",
        "kategori": "Liburan",
        "nominal": "1200000",
        "jangka_waktu": "12",
        "tanggal_mulai": tanggal,
        "status": "Premium",
        "asuransi": "off"
    }, follow_redirects=True)
    assert response.status_code == 200

def test_create_invalid_jangka(client):
    tanggal = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")
    response = client.post("/create", data={
        "nama": "Tabungan",
        "kategori": "Liburan",
        "nominal": "1200000",
        "jangka_waktu": "24",
        "tanggal_mulai": tanggal,
        "status": "Premium"
    }, follow_redirects=True)
    assert response.status_code == 200

def test_create_invalid_kategori(client):
    tanggal = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")
    response = client.post("/create", data={
        "nama": "Tabungan",
        "kategori": "TidakAda",
        "nominal": "1200000",
        "jangka_waktu": "12",
        "tanggal_mulai": tanggal,
        "status": "Premium"
    }, follow_redirects=True)
    assert response.status_code == 200

def test_create_missing_field(client):
    response = client.post("/create", data={}, follow_redirects=True)
    assert response.status_code == 200

def test_404(client):
    assert client.get("/tidak_ada").status_code == 404
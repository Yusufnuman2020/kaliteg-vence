# REST API Test Otomasyonu Framework'ü (Python / pytest)

YMH403 – Yazılım Kalite Güvencesi ve Testi dönem projesi. Hedef API: JSONPlaceholder
(`/posts`, `/comments`, `/users`, `/todos`).

## Kurulum ve çalıştırma
```bash
pip install -r requirements.txt
pytest                                   # yerel sahte sunucuya karşı
API_BASE_URL=https://jsonplaceholder.typicode.com pytest   # gerçek API'ye karşı
python scripts/run_fault_injection.py    # hata yakalama analizi
```
Çıktılar `reports/` altındadır: `report.html`, `junit.xml`, `summary.json`
(uç nokta kapsamı, süre), `fault_injection.json`.

## Yapı
| Yol | Görev |
|---|---|
| `framework/client.py` | requests tabanlı istemci, istek/süre kaydı |
| `framework/validators.py` | durum kodu, JSON şema, süre, Content-Type doğrulayıcıları |
| `framework/schemas.py` | Post/Comment/User/Todo JSON şemaları |
| `framework/config.py` | URL, zaman aşımı, süre eşiği, uç nokta kataloğu |
| `tests/` | CRUD, şema, negatif, parametrik, performans testleri |
| `data/test_data.json` | veri odaklı testlerin girdileri |
| `mock_server/server.py` | JSONPlaceholder'ı taklit eden sahte sunucu + hata enjeksiyonu |
| `.github/workflows/ci.yml` | her push'ta GitHub Actions ile test |

## Pytest işaretleri
`pytest -m crud`, `-m negative`, `-m schema`, `-m parametric`, `-m performance`

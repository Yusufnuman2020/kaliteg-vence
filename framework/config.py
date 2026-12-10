"""Merkezi yapılandırma. Değerler ortam değişkenleriyle ezilebilir."""
import os

# Boş bırakılırsa conftest.py yerel sahte sunucuyu (mock_server) başlatır.
# Gerçek API için: API_BASE_URL=https://jsonplaceholder.typicode.com
API_BASE_URL = os.getenv("API_BASE_URL", "").rstrip("/")
REQUEST_TIMEOUT = float(os.getenv("REQUEST_TIMEOUT", "10"))
MAX_RESPONSE_TIME = float(os.getenv("MAX_RESPONSE_TIME", "2.0"))  # saniye

# Hedef API'nin test edilmesi planlanan uç nokta kataloğu (kapsam ölçümü için).
ENDPOINT_CATALOG = [
    ("GET", "/posts"),
    ("GET", "/posts/{id}"),
    ("GET", "/posts/{id}/comments"),
    ("POST", "/posts"),
    ("PUT", "/posts/{id}"),
    ("PATCH", "/posts/{id}"),
    ("DELETE", "/posts/{id}"),
    ("GET", "/comments"),
    ("GET", "/users"),
    ("GET", "/users/{id}"),
    ("GET", "/todos"),
]

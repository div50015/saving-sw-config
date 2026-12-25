import requests
from urllib.parse import quote, unquote
import xml.etree.ElementTree as ET
from requests.auth import HTTPBasicAuth
from datetime import datetime


LOGIN = "+79518269326"
PASSWORD = "vtrcnehf2026$$%!"      # пароль приложения «Файлы WebDAV»
BASE_URL = "https://webdav.cloudbeeline.ru"
REMOTE_FILE = "/test/test.log"

def list_dir(path="/"):
    if not path.startswith("/"):
        path = "/" + path
    url = BASE_URL + quote(path)          # кириллица в пути кодируется
    resp = requests.request(
        "PROPFIND", url,
        auth=(LOGIN, PASSWORD),
        headers={"Depth": "1"},           # содержимое папки на один уровень
    )
    resp.raise_for_status()               # успешный ответ: 207 Multi-Status

    ns = {"d": "DAV:"}
    root = ET.fromstring(resp.content)
    items = []
    for r in root.findall("d:response", ns):
        href = unquote(r.find("d:href", ns).text)
        if href.rstrip("/") == path.rstrip("/"):
            continue                      # пропускаем саму папку
        prop = r.find("d:propstat/d:prop", ns)
        is_dir = prop.find("d:resourcetype/d:collection", ns) is not None
        size = prop.findtext("d:getcontentlength", default="", namespaces=ns)
        items.append((href, is_dir, size))
    return items


def read_file(login, app_password, base_url, remote_path):
    url = f"{base_url}{remote_path}"
    response = requests.get(
        url,
        auth=HTTPBasicAuth(login, app_password),
        timeout=30
    )
    if response.status_code == 200:
        return response.text
    else:
        print(f"CResponse code: {response.status_code}")
        print(f"Message error : {response.text[:200]}")
        return None


def append_to_file(login, app_password, base_url, remote_file, new_text):
    url = f"{base_url}{remote_file}"
    auth = HTTPBasicAuth(login, app_password)

    # 1. Скачать исходное содержимое
    resp = requests.get(url, auth=auth, timeout=30)
    if resp.status_code == 200:
        original = resp.text
    elif resp.status_code == 404:
        original = ""  # Файл не существует, создаём новый
    else:
        raise Exception(f"Ошибка чтения: {resp.status_code}")

    # 2. Объединить
    combined = original + new_text

    # 3. Загрузить обратно (перезапись)
    put_resp = requests.put(url, auth=auth, data=combined.encode("utf-8"), timeout=30)
    if put_resp.status_code in (200, 201, 204):
        print("Дозапись выполнена")
    else:
        raise Exception(f"Ошибка записи: {put_resp.status_code} {put_resp.text[:200]}")



for href, is_dir, size in list_dir("/test"):
    print(("[DIR] " if is_dir else "      ") + href, size)

content = read_file(LOGIN, PASSWORD, BASE_URL, REMOTE_FILE)
if content:
    print(REMOTE_FILE)
    print(content)

now = datetime.now()
append_to_file(LOGIN, PASSWORD, BASE_URL, REMOTE_FILE, f"Append to file current time {now} \n")
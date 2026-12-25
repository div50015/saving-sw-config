import requests
from urllib.parse import quote, unquote
import xml.etree.ElementTree as ET

LOGIN = "your_login@yandex.ru"
PASSWORD = "app_password"      # пароль приложения «Файлы WebDAV»
BASE_URL = "https://webdav.yandex.ru"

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

for href, is_dir, size in list_dir("/Documents"):
    print(("[DIR] " if is_dir else "      ") + href, size)
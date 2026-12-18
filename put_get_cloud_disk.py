import requests
from requests.auth import HTTPBasicAuth
from webdav3.client import Client
import xml.etree.ElementTree as ET


YANDEX_LOGIN = "yandex_webdav"  #
YANDEX_APP_PASSWORD = "eqyabmqywupkwytf"  #
REMOTE_FILE = "/test_dir/test.log"  #
# REMOTE_DIR = "/"


def read_file_from_yandex_disk(login, app_password, remote_path):

    url = f"https://webdav.yandex.ru/"
    # url = f"https://webdav.yandex.ru{remote_path}"

    response = requests.get(
        url,
        auth=HTTPBasicAuth(login, app_password),
        timeout=30
    )

    if response.status_code == 200:
        return response.content  #
    else:
        print(f"aaaaaaaa: {response.status_code}")
        print(f"bbbbbbbb: {response.text[:200]}")
        return None


if __name__ == "__main__":
    content = read_file_from_yandex_disk(YANDEX_LOGIN, YANDEX_APP_PASSWORD, REMOTE_FILE)
    if content:
        print(content)
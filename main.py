# Шаг 1 Selenium открывает Яндекс.Картинки в настоящем браузере.
# Из него берём: user-agent, cookies и ссылки на картинки.
# Шаг 2 Библиотека requests скачивает картинки, подставляя тот же user-agent и те же cookies что и у браузера
import os
import time
from urllib.parse import quote

import requests
from selenium import webdriver
from selenium.webdriver.common.by import By

QUERY = "акула"
COUNT = 20
FOLDER = "images"

os.makedirs(FOLDER, exist_ok=True)


driver = webdriver.Chrome()
driver.get("https://yandex.ru/images/search?text=" + quote(QUERY))

time.sleep(3)

for _ in range(3):
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(2)

user_agent = driver.execute_script("return navigator.userAgent;")

cookies = {}
for c in driver.get_cookies():
    cookies[c["name"]] = c["value"]


all_srcs = driver.execute_script(
    "return Array.from(document.images).map(img => img.src || img.dataset.src);"
)
print("Всего тегов img на странице:", len(all_srcs))
print("Заголовок страницы:", driver.title)              # помогает понять что за страница открылась

links = []
for src in all_srcs:
    # картинки яндекса лежат на сервере avatars.mds.yandex.net остальные иконки пропускаем
    if src and "avatars.mds.yandex.net" in src:
        if src.startswith("//"):
            src = "https:" + src
        if src not in links:             # одинаковые ссылки не повторяем
            links.append(src)

driver.quit()
links = links[:COUNT]
print("Найдено ссылок:", len(links))


headers = {"User-Agent": user_agent}

saved = 0
for i, link in enumerate(links, start=1):
    response = requests.get(link, headers=headers, cookies=cookies, timeout=15)

    if response.status_code == 200:
        path = os.path.join(FOLDER, f"{QUERY}_{i}.jpg")
        with open(path, "wb") as file:
            file.write(response.content)
        saved += 1
        print("Скачано:", path)
    else:
        print("Не удалось скачать, код ответа:", response.status_code)

print("Готово. Скачано картинок:", saved)
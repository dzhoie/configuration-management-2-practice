import urllib.request
import io
import tarfile

url = "https://dl-cdn.alpinelinux.org/alpine/v3.19/main/x86_64/APKINDEX.tar.gz"
print("Скачиваем...")
data = urllib.request.urlopen(url).read()

with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
    content = tar.extractfile("APKINDEX").read().decode("utf-8")

# Ищем блок с curl
blocks = content.split("\n\n")
for block in blocks:
    if "P:curl\n" in block:
        print("--- Найден блок curl ---")
        print(block)
        break

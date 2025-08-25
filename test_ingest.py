import requests

url = "http://localhost:8000/ingest/"
files = {"file": ("sample.pdf", open("sample.pdf", "rb"), "application/pdf")}

resp = requests.post(url, files=files)

print(resp.status_code)
print(resp.json())

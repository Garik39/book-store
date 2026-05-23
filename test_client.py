import requests
import os
url = "http://localhost:5000/books"

data = {
    "title": "Harry Potter and the Philosopher's Stone",
    "author": "J.K. Rowling",
    "date": "1997-06-26",
    "description": "The first novel in the Harry Potter series and Rowling's debut novel. It follows Harry Potter, a young wizard who discovers his magical heritage and his place in the wizarding world.",
}

files = {
    "image": open(os.path.join("C:\\", "Users", "Garik", "Downloads", "harry poter.webp"), "rb"),
    "pdf": open(os.path.join("C:\\", "Users", "Garik", "Downloads", "Harry Potter- Complete Collection.pdf"), "rb")
}

response = requests.post(url, data=data, files=files)

print(response.text)
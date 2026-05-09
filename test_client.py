import requests


# req = requests.post("http://localhost:5000/users", json={"name": "Bob", "age": 23})
req = requests.post("http://localhost:5000/books", json={"title":"harry poter",
                                                          "author":"rowan",
                                                          "date":"2010",
                                                          "description":"harri poteri arajin  girqy"})

# req = requests.put("http://localhost:5000/books/1",json={"title":"harry poter",
#                                                           "author":"rouling",
#                                                           "date":"2010",
#                                                           "description":"harri poteri arajin  girqy"})
# req = requests.delete("http://localhost:5000/books/1")

print(req.text)
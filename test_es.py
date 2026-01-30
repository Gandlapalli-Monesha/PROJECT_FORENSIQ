from elasticsearch import Elasticsearch

# Replace with your credentials
es = Elasticsearch(
    "http://localhost:9200",
    basic_auth=("elastic", "Cys1CYsf")
)

response = es.search(
    index="*",
    query={"match_all": {}},
    size=1
)

print("Connected!")
print(response["hits"]["total"])

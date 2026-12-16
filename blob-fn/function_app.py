import json
import os
from datetime import datetime, timezone

import azure.functions as func
from azure.data.tables import TableServiceClient, UpdateMode
from azure.storage.blob import BlobServiceClient

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)
CONN = os.environ["AzureWebJobsStorage"]


def get_table():
    service = TableServiceClient.from_connection_string(CONN)
    return service.create_table_if_not_exists("wordcounts")


def reply(data, status=200):
    return func.HttpResponse(
        json.dumps(data), status_code=status, mimetype="application/json"
    )


@app.route(route="upload/{name}", methods=["POST"])
def upload(req: func.HttpRequest) -> func.HttpResponse:
    name = req.route_params["name"]
    data = req.get_body()
    try:
        words = len(data.decode("utf-8").split())
    except UnicodeDecodeError:
        return reply({"error": "Only text files are supported"}, 400)

    blobs = BlobServiceClient.from_connection_string(CONN)
    blobs.get_blob_client("practice", name).upload_blob(data, overwrite=True)

    get_table().upsert_entity(
        {
            "PartitionKey": "files",
            "RowKey": name,
            "words": words,
            "uploaded": datetime.now(timezone.utc).isoformat(),
        },
        mode=UpdateMode.REPLACE,
    )
    return reply({"file": name, "words": words}, 201)


@app.route(route="results", methods=["GET"])
def results(req: func.HttpRequest) -> func.HttpResponse:
    return reply([
        {"file": e["RowKey"], "words": e["words"], "uploaded": e["uploaded"]}
        for e in get_table().list_entities()
    ])

import os
from azure.storage.blob import BlobServiceClient

svc = BlobServiceClient.from_connection_string(
    os.environ["AZURE_STORAGE_CONNECTION_STRING"]
)
for name in ["azure-webjobs-hosts", "azure-webjobs-secrets", "practice"]:
    container = svc.get_container_client(name)
    if not container.exists():
        container.create_container()
    print("ready:", name)

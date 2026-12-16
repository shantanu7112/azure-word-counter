# Azure Word Counter

A small full-stack app that counts the words in text files. Upload a `.txt` file in the browser, and a serverless Python function stores the file, counts its words and saves the result.

It was built and tested locally on [Floci](https://floci.io), an open-source Azure emulator. It has not been deployed to a live Azure subscription.

## Architecture

```mermaid
flowchart LR
    A[React + Vite] -->|POST /api/upload/name| B[Azure Functions, Python]
    A -->|GET /api/results| B
    B -->|file| C[(Blob Storage)]
    B <-->|word count| D[(Table Storage)]
```

- **Blob Storage** holds the uploaded files.
- **Table Storage** holds the word count and upload time for each file, so results can be listed without reopening the files.

## Tech stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite |
| Backend | Python, Azure Functions (v2 programming model) |
| Storage | Azure Blob Storage, Azure Table Storage |
| Local environment | Floci, Docker, Azure Functions Core Tools |

## API

| Method | Route | Description |
|---|---|---|
| `POST` | `/api/upload/{name}` | Stores the request body as a file and returns its word count |
| `GET` | `/api/results` | Lists every file with its word count and upload time |

Example:

```bash
echo "learning azure functions locally" > notes.txt
curl -H "Content-Type: text/plain" --data-binary @notes.txt \
  http://localhost:7071/api/upload/notes.txt
```

```json
{"file": "notes.txt", "words": 4}
```

Files that are not UTF-8 text return a `400` error.

## Run it locally

**You need:** Docker Desktop, Python, Node.js, the [Floci CLI](https://github.com/floci-io/floci-cli) and Azure Functions Core Tools v4.

### 1. Start the emulator and install the backend

Run these from the project root:

```bash
floci az start
eval "$(floci az env)"

python3 -m venv .venv
source .venv/bin/activate
cd blob-fn
pip install -r requirements.txt
```

### 2. Create the settings file and storage containers

```bash
cat > local.settings.json <<EOF
{
  "IsEncrypted": false,
  "Values": {
    "FUNCTIONS_WORKER_RUNTIME": "python",
    "AzureWebJobsStorage": "$AZURE_STORAGE_CONNECTION_STRING",
    "AzureWebJobsSecretStorageType": "files"
  }
}
EOF

python setup_storage.py
```

### 3. Start the API

```bash
func start
```

### 4. Start the frontend

In a second terminal, from the project root:

```bash
cd web
npm install
npm run dev
```

Open the address Vite prints, usually `http://localhost:5173`. Vite forwards `/api` requests to the function on port 7071.

## Project structure

```
blob-fn/
  function_app.py      API endpoints
  setup_storage.py     Creates the storage containers
  requirements.txt
web/
  src/App.jsx          Upload form and results table
  vite.config.js       Dev server and API proxy
```

## Known limitations

- The API has no authentication, so it is not ready for public use.
- If the file saves but the table write fails, the file has no recorded result.
- Uploading a file with an existing name replaces the earlier file and its result.

## Next steps

- Process files automatically with a blob trigger. Floci 0.18.0 could not run one (it returned `501 Not Implemented`), so this will use Azurite.
- Add tests and a GitHub Actions workflow.
- Add authentication and deploy to Azure.

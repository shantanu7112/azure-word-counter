import { useEffect, useState } from "react";

async function getResults() {
  const res = await fetch("/api/results");
  if (!res.ok) throw new Error("Could not load results");
  return res.json();
}

export default function App() {
  const [rows, setRows] = useState([]);
  const [message, setMessage] = useState("");

  useEffect(() => {
    getResults().then(setRows).catch((e) => setMessage(e.message));
  }, []);

  async function handleUpload(event) {
    const input = event.target;
    const file = input.files[0];
    if (!file) return;
    setMessage(`Uploading ${file.name}...`);
    try {
      const res = await fetch(`/api/upload/${encodeURIComponent(file.name)}`, {
        method: "POST",
        headers: { "Content-Type": "text/plain" },
        body: file,
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(data.error || "Upload failed");
      setMessage(`${data.file} has ${data.words} words`);
      setRows(await getResults());
    } catch (e) {
      setMessage(e.message);
    } finally {
      input.value = "";
    }
  }

  return (
    <main style={{ maxWidth: 640, margin: "40px auto", padding: 16 }}>
      <h1>Word Counter</h1>
      <label>
        Choose a text file:{" "}
        <input type="file" accept=".txt" onChange={handleUpload} />
      </label>
      <p role="status">{message}</p>
      <table style={{ width: "100%", textAlign: "left" }}>
        <thead>
          <tr><th>File</th><th>Words</th><th>Uploaded</th></tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.file}>
              <td>{r.file}</td>
              <td>{r.words}</td>
              <td>{new Date(r.uploaded).toLocaleString()}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </main>
  );
}
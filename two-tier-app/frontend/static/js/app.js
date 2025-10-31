document.getElementById("fetchBtn").addEventListener("click", async () => {
    const apiKey = document.getElementById("apiKey").value;
    const result = document.getElementById("result");
    result.textContent = "Fetching data...";

    const res = await fetch("/api/data", {
        headers: { "x-api-key": apiKey }
    });

    const data = await res.json();
    result.textContent = JSON.stringify(data, null, 2);
});

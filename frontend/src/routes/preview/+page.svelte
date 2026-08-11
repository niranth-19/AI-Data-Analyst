<script lang="ts">
    import { page } from "$app/state";

    let loading = $state(true);
    let errorMessage = $state("");
    let datasetId = $state("");
    let totalRows = $state(0);
    let totalColumns = $state(0);
    let columnNames = $state<string[]>([]);
    let dataTypes = $state<Record<string, string>>({});
    let missingValues = $state<Record<string, number>>({});
    let duplicateRows = $state(0);
    let memoryUsage = $state(0);
    let previewData = $state<Record<string, unknown>[]>([]);
    let previewType = $state("head");

    function getDatasetId() {
        return page.url.searchParams.get("dataset_id") || "";
    }

    async function loadDatasetInfo() {
        const response = await fetch(
            `http://127.0.0.1:8000/preview/info?dataset_id=${encodeURIComponent(datasetId)}`,
            { method: "POST" }
        );

        const data = await response.json();

        if (!data.success) {
            throw new Error(data.message || "Unable to load dataset information.");
        }

        totalRows = data.total_rows;
        totalColumns = data.total_columns;
        columnNames = data.column_names ?? [];
        dataTypes = data.data_types ?? {};
        missingValues = data.missing_values ?? {};
        duplicateRows = data.duplicate_rows ?? 0;
        memoryUsage = data.memory_usage_kb ?? 0;
    }

    async function loadPreview(type: string) {
        loading = true;
        errorMessage = "";

        try {
            const response = await fetch(
                `http://127.0.0.1:8000/preview/${type}?dataset_id=${encodeURIComponent(datasetId)}`,
                { method: "POST" }
            );

            const data = await response.json();

            if (!data.success) {
                throw new Error(data.message || "Unable to load preview.");
            }

            previewData = data.data ?? [];
            previewType = type;
        } catch (error) {
            console.error(error);

            errorMessage =
                error instanceof Error
                    ? error.message
                    : "Unable to load dataset preview.";
        } finally {
            loading = false;
        }
    }

    async function loadDataset() {
        datasetId = getDatasetId();

        if (!datasetId) {
            errorMessage = "Dataset ID is missing.";
            loading = false;
            return;
        }

        try {
            await loadDatasetInfo();
            await loadPreview("head");
        } catch (error) {
            console.error(error);

            errorMessage =
                error instanceof Error
                    ? error.message
                    : "Unable to load dataset.";

            loading = false;
        }
    }

    loadDataset();
</script>

<svelte:head>
    <title>Dataset Preview - AI Data Analyst</title>
</svelte:head>

<header>
    <div>
        <h1>AI Data Analyst</h1>
        <p>Dataset Preview</p>
    </div>
    <nav>
        <a href="/">Dashboard</a>
        <a href="/history">History</a>
    </nav>
</header>

<main>
    <section class="page-heading">
        <h2>Dataset Preview</h2>
        <p>Review your uploaded dataset before analysis.</p>
    </section>

    {#if errorMessage}
        <div class="error">
            ❌ {errorMessage}
        </div>
    {:else if loading && previewData.length === 0}
        <div class="loading">
            Loading dataset...
        </div>
    {:else}
        <section class="dataset-id-card">
            <strong>Dataset ID</strong>
            <p>{datasetId}</p>
        </section>

        <section class="stats">
            <div class="stat-card">
                <span class="stat-icon">📊</span>
                <div>
                    <strong>{totalRows}</strong>
                    <p>Total Rows</p>
                </div>
            </div>

            <div class="stat-card">
                <span class="stat-icon">📋</span>
                <div>
                    <strong>{totalColumns}</strong>
                    <p>Total Columns</p>
                </div>
            </div>

            <div class="stat-card">
                <span class="stat-icon">⚠️</span>
                <div>
                    <strong>{duplicateRows}</strong>
                    <p>Duplicate Rows</p>
                </div>
            </div>

            <div class="stat-card">
                <span class="stat-icon">💾</span>
                <div>
                    <strong>{memoryUsage} KB</strong>
                    <p>Memory Usage</p>
                </div>
            </div>
        </section>

        <section class="preview-card">
            <div class="preview-header">
                <div>
                    <h2>Data Preview</h2>
                    <p>Showing {previewData.length} rows</p>
                </div>

                <div class="buttons">
                    <button
                        class:active={previewType === "head"}
                        onclick={() => loadPreview("head")}
                    >
                        First Rows
                    </button>

                    <button
                        class:active={previewType === "tail"}
                        onclick={() => loadPreview("tail")}
                    >
                        Last Rows
                    </button>

                    <button
                        class:active={previewType === "sample"}
                        onclick={() => loadPreview("sample")}
                    >
                        Random Sample
                    </button>
                </div>
            </div>

            {#if loading}
                <div class="table-loading">
                    Loading...
                </div>
            {:else if previewData.length === 0}
                <div class="empty">
                    No preview data available.
                </div>
            {:else}
                <div class="table-wrapper">
                    <table>
                        <thead>
                            <tr>
                                {#each columnNames as column}
                                    <th>{column}</th>
                                {/each}
                            </tr>
                        </thead>

                        <tbody>
                            {#each previewData as row}
                                <tr>
                                    {#each columnNames as column}
                                        <td>{String(row[column] ?? "")}</td>
                                    {/each}
                                </tr>
                            {/each}
                        </tbody>
                    </table>
                </div>
            {/if}
        </section>

        <section class="columns-card">
            <h2>Column Information</h2>

            <div class="column-table-wrapper">
                <table class="column-table">
                    <thead>
                        <tr>
                            <th>Column</th>
                            <th>Data Type</th>
                            <th>Missing Values</th>
                        </tr>
                    </thead>

                    <tbody>
                        {#each columnNames as column}
                            <tr>
                                <td>
                                    <strong>{column}</strong>
                                </td>
                                <td>
                                    {dataTypes[column] ?? "Unknown"}
                                </td>
                                <td>
                                    {missingValues[column] ?? 0}
                                </td>
                            </tr>
                        {/each}
                    </tbody>
                </table>
            </div>
        </section>

        <section class="clean-section">
            <div class="clean-icon">🧹</div>

            <div class="clean-content">
                <h2>Ready to Clean Your Dataset?</h2>
                <p>
                    Detect missing values, duplicate rows, incorrect data
                    types and other data quality issues.
                </p>
            </div>

            <a
                class="clean-button"
                href={`/clean?dataset_id=${encodeURIComponent(datasetId)}`}
            >
                🧹 Clean Dataset
            </a>
        </section>

        <div class="actions">
            <a href="/" class="back-button">
                ← Back to Dashboard
            </a>
        </div>
    {/if}
</main>

<style>
:global(body){
    margin:0;
    font-family:Arial,Helvetica,sans-serif;
    background:#f8fafc;
    color:#172033;
}
header{
    display:flex;
    justify-content:space-between;
    align-items:center;
    padding:20px 40px;
    background:white;
    border-bottom:1px solid #e5e7eb;
}
header h1{
    margin:0;
    font-size:24px;
}
header p{
    margin:6px 0 0;
    color:#64748b;
}
nav{
    display:flex;
    gap:25px;
}
nav a{
    text-decoration:none;
    color:#172033;
    font-weight:600;
}
nav a:hover{
    color:#2563eb;
}
main{
    max-width:1250px;
    margin:auto;
    padding:45px 25px;
}
.page-heading{
    text-align:center;
    margin-bottom:35px;
}
.page-heading h2{
    font-size:40px;
    margin:0 0 10px;
}
.page-heading p{
    color:#64748b;
    font-size:17px;
}
.dataset-id-card{
    background:white;
    padding:20px;
    border-radius:12px;
    border:1px solid #e5e7eb;
    margin-bottom:25px;
}
.dataset-id-card p{
    margin:8px 0 0;
    font-family:monospace;
    color:#475569;
    word-break:break-all;
}
.stats{
    display:grid;
    grid-template-columns:repeat(4,1fr);
    gap:20px;
    margin-bottom:30px;
}
.stat-card{
    display:flex;
    align-items:center;
    gap:15px;
    background:white;
    padding:22px;
    border-radius:12px;
    border:1px solid #e5e7eb;
}
.stat-icon{
    font-size:30px;
}
.stat-card strong{
    font-size:24px;
}
.stat-card p{
    margin:5px 0 0;
    color:#64748b;
}
.preview-card,
.columns-card{
    background:white;
    border-radius:14px;
    border:1px solid #e5e7eb;
    padding:25px;
    margin-bottom:30px;
}
.preview-header{
    display:flex;
    justify-content:space-between;
    align-items:center;
    gap:20px;
    margin-bottom:20px;
}
.preview-header h2,
.columns-card h2{
    margin:0;
}
.preview-header p{
    margin:6px 0 0;
    color:#64748b;
}
.buttons{
    display:flex;
    gap:10px;
    flex-wrap:wrap;
}
button{
    border:1px solid #cbd5e1;
    background:white;
    padding:9px 14px;
    border-radius:7px;
    cursor:pointer;
    font-weight:600;
    color:#334155;
}
button:hover{
    background:#f1f5f9;
}
button.active{
    background:#2563eb;
    color:white;
    border-color:#2563eb;
}
.table-wrapper,
.column-table-wrapper{
    width:100%;
    overflow-x:auto;
}
table{
    width:100%;
    border-collapse:collapse;
    min-width:800px;
}
th{
    background:#f1f5f9;
    color:#334155;
    font-weight:700;
}
th,
td{
    padding:12px 14px;
    text-align:left;
    border-bottom:1px solid #e5e7eb;
    white-space:nowrap;
}
tbody tr:hover{
    background:#f8fafc;
}
.column-table{
    margin-top:20px;
    min-width:600px;
}
.loading,
.table-loading,
.empty{
    background:white;
    padding:40px;
    text-align:center;
    border-radius:12px;
    color:#64748b;
}
.error{
    background:#fee2e2;
    color:#991b1b;
    padding:18px;
    border-radius:10px;
    text-align:center;
    font-weight:600;
}
.clean-section{
    display:flex;
    align-items:center;
    gap:20px;
    background:#eff6ff;
    border:1px solid #bfdbfe;
    border-radius:14px;
    padding:25px;
    margin-bottom:25px;
}
.clean-icon{
    font-size:45px;
}
.clean-content{
    flex:1;
}
.clean-content h2{
    margin:0 0 7px;
    font-size:22px;
}
.clean-content p{
    margin:0;
    color:#475569;
    line-height:1.5;
}
.clean-button{
    display:inline-block;
    padding:13px 22px;
    background:#2563eb;
    color:white;
    text-decoration:none;
    border-radius:8px;
    font-weight:700;
    white-space:nowrap;
}
.clean-button:hover{
    background:#1d4ed8;
}
.actions{
    text-align:center;
    margin-top:25px;
}
.back-button{
    display:inline-block;
    padding:12px 22px;
    background:#334155;
    color:white;
    text-decoration:none;
    border-radius:8px;
    font-weight:600;
}
.back-button:hover{
    background:#1e293b;
}
@media(max-width:900px){
    .stats{
        grid-template-columns:1fr 1fr;
    }
    .preview-header{
        flex-direction:column;
        align-items:flex-start;
    }
    .clean-section{
        flex-direction:column;
        text-align:center;
    }
    .clean-button{
        width:100%;
        box-sizing:border-box;
        text-align:center;
    }
}
@media(max-width:600px){
    header{
        flex-direction:column;
        gap:15px;
        padding:20px;
    }
    main{
        padding:30px 15px;
    }
    .stats{
        grid-template-columns:1fr;
    }
    .page-heading h2{
        font-size:32px;
    }
}
</style>
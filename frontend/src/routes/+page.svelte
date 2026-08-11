<script lang="ts">
    let selectedFile = $state<File | null>(null);
    let uploading = $state(false);

    let uploadMessage = $state("");
    let uploadSuccess = $state(false);

    let datasetId = $state("");
    let rows = $state(0);
    let columns = $state<string[]>([]);

    function handleFileChange(event: Event) {
        const input = event.currentTarget as HTMLInputElement;

        if (input.files && input.files.length > 0) {
            selectedFile = input.files[0];

            uploadMessage = "";
            uploadSuccess = false;
            datasetId = "";
            rows = 0;
            columns = [];
        }
    }

    async function uploadFile() {
        if (!selectedFile) {
            uploadMessage = "Please choose a CSV or Excel file.";
            uploadSuccess = false;
            return;
        }

        uploading = true;
        uploadMessage = "";
        uploadSuccess = false;

        const formData = new FormData();
        formData.append("file", selectedFile);

        try {
            const response = await fetch(
                "http://127.0.0.1:8000/upload/",
                {
                    method: "POST",
                    body: formData
                }
            );

            const data = await response.json();

            console.log("Backend response:", data);

            if (data.success) {
                uploadSuccess = true;
                uploadMessage = data.message;

                datasetId = data.dataset_id;
                rows = data.rows;
                columns = data.columns;
            } else {
                uploadSuccess = false;
                uploadMessage = data.message;
            }
        } catch (error) {
            console.error("Upload error:", error);

            uploadSuccess = false;
            uploadMessage =
                "Unable to connect to FastAPI. Make sure the backend is running.";
        } finally {
            uploading = false;
        }
    }
</script>

<svelte:head>
    <title>AI Data Analyst</title>
</svelte:head>

<header>
    <div>
        <h1>AI Data Analyst</h1>
        <p>Upload your data and get intelligent analysis</p>
    </div>

    <nav>
        <a href="/">Dashboard</a>
        <a href="/history">History</a>
    </nav>
</header>

<main>

    <!-- Hero Section -->
    <section class="hero">

        <h2>Analyze Your Data</h2>

        <p>
            Upload a CSV or Excel file to generate insights,
            analysis and reports.
        </p>

    </section>


    <!-- Upload Section -->
    <section class="upload-card">

        <div class="icon">📊</div>

        <h2>Upload Dataset</h2>

        <p>Supported formats: CSV, XLS, XLSX</p>


        <!-- File Selection -->

        <div class="file-input-wrapper">

            <input
                id="dataset-file"
                type="file"
                accept=".csv,.xls,.xlsx"
                onchange={handleFileChange}
            />

        </div>


        <!-- Selected File -->

        {#if selectedFile}

            <div class="selected-file">

                <p>
                    Selected file:
                    <strong>{selectedFile.name}</strong>
                </p>

            </div>

        {:else}

            <p class="no-file">
                No file selected
            </p>

        {/if}


        <!-- Upload Button -->

        <button
            type="button"
            onclick={uploadFile}
            disabled={!selectedFile || uploading}
        >

            {#if uploading}
                Uploading...
            {:else}
                Upload Dataset
            {/if}

        </button>


        <!-- Message -->

        {#if uploadMessage}

            <div
                class="message"
                class:success={uploadSuccess}
                class:error={!uploadSuccess}
            >

                {uploadMessage}

            </div>

        {/if}


        <!-- Upload Result -->

        {#if uploadSuccess}

            <div class="result">

                <h3>
                    Upload Successful ✅
                </h3>


                <div class="result-item">

                    <strong>
                        Dataset ID
                    </strong>

                    <p class="dataset-id">
                        {datasetId}
                    </p>

                </div>


                <div class="result-item">

                    <strong>
                        Rows
                    </strong>

                    <p>
                        {rows}
                    </p>

                </div>


                <div class="result-item">

                    <strong>
                        Columns
                    </strong>

                    <p>
                        {columns.length}
                    </p>

                </div>


                {#if columns.length > 0}

                    <div class="columns">

                        <strong>
                            Column Names
                        </strong>

                        <div class="column-list">

                            {#each columns as column}

                                <span class="column">
                                    {column}
                                </span>

                            {/each}

                        </div>

                    </div>

                {/if}


                <!-- VIEW DATASET BUTTON -->

                <a
                    class="view-button"
                    href={`/preview?dataset_id=${encodeURIComponent(datasetId)}`}
                >
                    View Dataset
                </a>

            </div>

        {/if}

    </section>


    <!-- Features -->

    <section class="features">

        <div class="feature">

            <div class="feature-icon">
                🔍
            </div>

            <h3>
                AI Analysis
            </h3>

            <p>
                Automatically analyze your uploaded dataset.
            </p>

        </div>


        <div class="feature">

            <div class="feature-icon">
                📈
            </div>

            <h3>
                Insights
            </h3>

            <p>
                Get useful patterns and analysis insights.
            </p>

        </div>


        <div class="feature">

            <div class="feature-icon">
                📄
            </div>

            <h3>
                Reports
            </h3>

            <p>
                Generate and download analysis reports.
            </p>

        </div>


        <div class="feature">

            <div class="feature-icon">
                🕘
            </div>

            <h3>
                History
            </h3>

            <p>
                View your previously generated analyses.
            </p>

        </div>

    </section>

</main>


<style>

    :global(body) {

        margin: 0;

        font-family:
            Arial,
            Helvetica,
            sans-serif;

        background: #f8fafc;

        color: #172033;

    }


    header {

        display: flex;

        justify-content: space-between;

        align-items: center;

        padding: 20px 40px;

        background: white;

        border-bottom:
            1px solid #e5e7eb;

    }


    header h1 {

        margin: 0;

        font-size: 24px;

    }


    header p {

        margin:
            6px 0 0;

        color:
            #64748b;

    }


    nav {

        display: flex;

        gap: 25px;

    }


    nav a {

        text-decoration: none;

        color:
            #172033;

        font-weight:
            600;

    }


    nav a:hover {

        color:
            #2563eb;

    }


    main {

        max-width:
            1200px;

        margin:
            auto;

        padding:
            50px 25px;

    }


    .hero {

        text-align:
            center;

        margin-bottom:
            40px;

    }


    .hero h2 {

        font-size:
            42px;

        margin:
            0 0 10px;

    }


    .hero p {

        color:
            #64748b;

        font-size:
            18px;

    }


    .upload-card {

        background:
            white;

        border:
            2px dashed #cbd5e1;

        border-radius:
            16px;

        padding:
            50px;

        text-align:
            center;

    }


    .icon {

        font-size:
            50px;

    }


    .upload-card h2 {

        font-size:
            26px;

    }


    .upload-card p {

        color:
            #64748b;

    }


    .file-input-wrapper {

        margin:
            25px 0 10px;

    }


    input[type="file"] {

        font-size:
            16px;

        cursor:
            pointer;

    }


    .selected-file {

        margin:
            15px 0;

        padding:
            10px;

    }


    .selected-file p {

        margin:
            0;

    }


    .no-file {

        margin:
            15px 0;

        color:
            #94a3b8;

    }


    button {

        display:
            block;

        margin:
            20px auto;

        padding:
            13px 28px;

        border:
            none;

        border-radius:
            8px;

        background:
            #2563eb;

        color:
            white;

        font-size:
            16px;

        font-weight:
            600;

        cursor:
            pointer;

    }


    button:hover:not(:disabled) {

        background:
            #1d4ed8;

    }


    button:disabled {

        opacity:
            0.5;

        cursor:
            not-allowed;

    }


    .message {

        margin:
            20px auto;

        padding:
            14px;

        border-radius:
            8px;

        max-width:
            600px;

        font-weight:
            600;

    }


    .success {

        background:
            #dcfce7;

        color:
            #166534;

    }


    .error {

        background:
            #fee2e2;

        color:
            #991b1b;

    }


    .result {

        margin-top:
            25px;

        padding:
            25px;

        background:
            #f1f5f9;

        border-radius:
            10px;

        text-align:
            left;

    }


    .result h3 {

        color:
            #166534;

        margin-top:
            0;

    }


    .result-item {

        margin:
            15px 0;

    }


    .result-item p {

        margin:
            5px 0;

    }


    .dataset-id {

        word-break:
            break-all;

        font-family:
            monospace;

        color:
            #334155;

        background:
            white;

        padding:
            10px;

        border-radius:
            6px;

    }


    .columns {

        margin-top:
            20px;

    }


    .column-list {

        display:
            flex;

        flex-wrap:
            wrap;

        gap:
            8px;

        margin-top:
            10px;

    }


    .column {

        background:
            white;

        border:
            1px solid #cbd5e1;

        padding:
            6px 10px;

        border-radius:
            6px;

        font-size:
            14px;

    }


    /* VIEW DATASET */

    .view-button {

        display:
            block;

        width:
            fit-content;

        margin:
            25px auto 0;

        padding:
            13px 28px;

        background:
            #16a34a;

        color:
            white;

        text-decoration:
            none;

        border-radius:
            8px;

        font-weight:
            600;

        text-align:
            center;

    }


    .view-button:hover {

        background:
            #15803d;

    }


    .features {

        display:
            grid;

        grid-template-columns:
            repeat(4, 1fr);

        gap:
            20px;

        margin-top:
            40px;

    }


    .feature {

        background:
            white;

        padding:
            25px;

        border-radius:
            12px;

        text-align:
            center;

        border:
            1px solid #e5e7eb;

    }


    .feature-icon {

        font-size:
            35px;

    }


    .feature h3 {

        margin-bottom:
            8px;

    }


    .feature p {

        color:
            #64748b;

    }


    @media (max-width: 800px) {

        .features {

            grid-template-columns:
                1fr 1fr;

        }


        header {

            padding:
                20px;

        }


        main {

            padding:
                30px 15px;

        }


        .upload-card {

            padding:
                30px 15px;

        }

    }


    @media (max-width: 500px) {

        .features {

            grid-template-columns:
                1fr;

        }


        header {

            flex-direction:
                column;

            gap:
                15px;

        }


        .hero h2 {

            font-size:
                32px;

        }

    }

</style>
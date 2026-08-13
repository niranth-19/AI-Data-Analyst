<script lang="ts">
import { page } from "$app/state";

const API_BASE = "http://127.0.0.1:8000";

let datasetId = $derived(
    page.url.searchParams.get("dataset_id") ?? ""
);

let question = $state("");
let loading = $state(true);
let asking = $state(false);
let generatingReport = $state(false);

let message = $state("");
let messageSuccess = $state(false);

let answer = $state("");

type ChartData = {
    chart_id: string;
    chart_type: string;
    file_name: string;
    download_url: string;
};

let chart = $state<ChartData | null>(null);
type ChartStatistics = Record<string, unknown>;
function formatStatisticValue(value: unknown): string {
    if (value === null || value === undefined) {
        return "N/A";
    }

    if (typeof value === "object") {
        return JSON.stringify(value, null, 2);
    }

    return String(value);
}

let chartStatistics = $state<ChartStatistics | null>(null);
let chartInsights = $state<string[]>([]);
let datasetInsights = $state<string[]>([]);

let totalRows = $state(0);
let totalColumns = $state(0);
let columnNames = $state<string[]>([]);

async function loadDatasetInfo() {
    if (!datasetId) {
        message = "Dataset ID is missing.";
        messageSuccess = false;
        loading = false;
        return;
    }

    try {
        const response = await fetch(
            `${API_BASE}/preview/info?dataset_id=${encodeURIComponent(datasetId)}`,
            {
                method: "POST"
            }
        );

        if (!response.ok) {
            throw new Error(
                `Server returned ${response.status}`
            );
        }

        const data = await response.json();

        if (!data.success) {
            message =
                data.message ??
                "Unable to load dataset.";
            messageSuccess = false;
            return;
        }

        totalRows = data.total_rows;
        totalColumns = data.total_columns;
        columnNames = data.column_names ?? [];

    } catch (error) {
        console.error(
            "Dataset information error:",
            error
        );

        if (error instanceof Error) {
            message = error.message;
        } else {
            message =
                "Unable to connect to FastAPI.";
        }

        messageSuccess = false;

    } finally {
        loading = false;
    }
}

async function askQuestion() {
    if (!datasetId) {
        message = "Dataset ID is missing.";
        messageSuccess = false;
        return;
    }

    if (question.trim() === "") {
        message = "Please enter a question about your dataset.";
        messageSuccess = false;
        return;
    }

    if (asking) {
        return;
    }

    asking = true;

    // Clear previous result
    answer = "";
    chart = null;
    chartStatistics = null;
    chartInsights = [];
    datasetInsights = [];
    message = "";

    try {
        const params = new URLSearchParams();

        params.set(
            "dataset_id",
            datasetId
        );

        params.set(
            "question",
            question.trim()
        );

        const response = await fetch(
            `${API_BASE}/ai/chat?${params.toString()}`,
            {
                method: "POST"
            }
        );

        if (!response.ok) {
            throw new Error(
                `Server returned ${response.status}`
            );
        }

        const data = await response.json();

        console.log(
            "FULL AI RESPONSE:",
            data
        );

        if (data.success === false) {
            message =
                data.message ??
                "Unable to analyze the dataset.";

            messageSuccess = false;
            return;
        }

        // =====================================
        // CHART RESPONSE
        // =====================================

        if (
            data.type === "chart" &&
            data.chart
        ) {
            chart = {
                chart_id: data.chart.chart_id,
                chart_type: data.chart.chart_type,
                file_name: data.chart.file_name,
                download_url: data.chart.download_url
            };

            chartStatistics =
                data.statistics ?? null;

            chartInsights =
                Array.isArray(data.insights)
                    ? data.insights
                    : [];

            answer = "";

            message =
                "Chart generated successfully.";

            messageSuccess = true;

            return;
        }

        // NORMAL AI RESPONSE

        answer =
            data.response ??
            "No answer was returned.";

        datasetInsights =
            Array.isArray(data.dataset_insights)
                ? data.dataset_insights
                : [];

        message =
            "AI analysis completed successfully.";

        messageSuccess = true;

    } catch (error) {

        console.error(
            "Ask AI error:",
            error
        );

        if (error instanceof Error) {
            message = error.message;
        } else {
            message =
                "Unable to connect to the AI backend.";
        }

        messageSuccess = false;

    } finally {

        asking = false;
    }
}

function clearQuestion() {
    question = "";
    answer = "";
    chart = null;
    chartStatistics = null;
    chartInsights = [];
    message = "";
    messageSuccess = false;
}

async function generateReport() {

    if (!datasetId) {
        message = "Dataset ID is missing.";
        messageSuccess = false;
        return;
    }

    if (generatingReport) {
        return;
    }

    generatingReport = true;
    message = "";

    try {

        const response = await fetch(
            `${API_BASE}/report/generate?dataset_id=${encodeURIComponent(datasetId)}`,
            {
                method: "POST"
            }
        );

        if (!response.ok) {
            throw new Error(
                `Server returned ${response.status}`
            );
        }

        const data = await response.json();

        console.log(
            "REPORT RESPONSE:",
            data
        );

        if (!data.success) {

            message =
                data.message ??
                "Unable to generate report.";

            messageSuccess = false;
            return;
        }

        message = "Analysis report generated successfully.";
        messageSuccess = true;

        // Download the generated PDF
        const downloadUrl =
            `${API_BASE}${data.download_url}`;

        window.open(
            downloadUrl,
            "_blank"
        );

    } catch (error) {

        console.error(
            "Report generation error:",
            error
        );

        if (error instanceof Error) {
            message = error.message;
        } else {
            message =
                "Unable to generate analysis report.";
        }

        messageSuccess = false;

    } finally {

        generatingReport = false;
    }
}

loadDatasetInfo();
</script>

<svelte:head>
    <title>AI Analysis - AI Data Analyst</title>
</svelte:head>

<header>
    <div>
        <h1>AI Data Analyst</h1>
        <p>Ask questions about your dataset</p>
    </div>

    <nav>
        <a href="/">Dashboard</a>
        <a href={`/preview?dataset_id=${datasetId}`}>Preview</a>
        <a href={`/clean?dataset_id=${datasetId}`}>Cleaning</a>
        <a href="/history">History</a>
    </nav>
</header>

<main>

    <section class="page-heading">
        <div class="icon">🤖</div>

        <h2>AI Data Analysis</h2>

        <p>
            Ask questions about your cleaned dataset
            and get intelligent answers.
        </p>

        {#if datasetId}
            <div class="dataset-id">
                Dataset ID:
                <strong>{datasetId}</strong>
            </div>
        {/if}
    </section>

    {#if loading}

        <div class="loading">
            Loading dataset information...
        </div>

    {:else}

        {#if message}

            <div
                class="message"
                class:success={messageSuccess}
                class:error={!messageSuccess}
            >
                {message}
            </div>

        {/if}

        <section class="dataset-card">

            <div class="section-title">

                <div>
                    <h2>📊 Your Dataset</h2>

                    <p>
                        Dataset ready for AI analysis.
                    </p>
                </div>

            </div>

            <div class="dataset-stats">

                <div class="stat">

                    <span class="stat-icon">
                        📋
                    </span>

                    <div>
                        <strong>{totalRows}</strong>
                        <span>Total Rows</span>
                    </div>

                </div>

                <div class="stat">

                    <span class="stat-icon">
                        📊
                    </span>

                    <div>
                        <strong>{totalColumns}</strong>
                        <span>Total Columns</span>
                    </div>

                </div>

            </div>

            {#if columnNames.length > 0}

                <div class="columns">

                    <strong>
                        Available Columns
                    </strong>

                    <div class="column-list">

                        {#each columnNames as column}

                            <span class="column">
                                {column}
                            </span>

                        {/each}

                    </div>

                </div>

            {/if}

        </section>

        <section class="ask-card">

            <div class="section-title">

                <div>
                    <h2>💬 Ask AI About Your Data</h2>

                    <p>
                        Ask a question in natural language.
                    </p>
                </div>

            </div>

            <div class="question-area">

                <label for="question">
                    Your Question
                </label>

                <textarea
                    id="question"
                    bind:value={question}
                    placeholder="Example: What is the average salary?"
                    rows="5"
                    disabled={asking}
                ></textarea>

            </div>

            <div class="example-section">

                <p>
                    <strong>
                        Try asking:
                    </strong>
                </p>

                <div class="examples">

                    <button
                        type="button"
                        onclick={() =>
                            question =
                                "What is the average salary?"
                        }
                        disabled={asking}
                    >
                        What is the average salary?
                    </button>

                    <button
                        type="button"
                        onclick={() =>
                            question =
                                "Which department has the highest salary?"
                        }
                        disabled={asking}
                    >
                        Which department has the highest salary?
                    </button>

                    <button
                        type="button"
                        onclick={() =>
                            question =
                                "How many employees are there?"
                        }
                        disabled={asking}
                    >
                        How many employees are there?
                    </button>

                    <button
                        type="button"
                        onclick={() =>
                            question =
                                "What is the average age?"
                        }
                        disabled={asking}
                    >
                        What is the average age?
                    </button>

                </div>

            </div>

            <div class="ask-actions">

                <button
                    class="clear-button"
                    type="button"
                    onclick={clearQuestion}
                    disabled={asking}
                >
                    Clear
                </button>

                <button
                    class="ask-button"
                    type="button"
                    onclick={askQuestion}
                    disabled={
                        asking ||
                        question.trim() === ""
                    }
                >

                    {#if asking}

                        ⏳ Analyzing...

                    {:else}

                        ✨ Ask AI

                    {/if}

                </button>

            </div>

        </section>

        {#if answer}

            <section class="answer-card">

                <div class="answer-header">

                    <div class="answer-icon">
                        🤖
                    </div>

                    <div>
                        <h2>AI Answer</h2>

                        <p>
                            Analysis based on your dataset.
                        </p>
                    </div>

                </div>

                <div class="answer-content">
                    {answer}
                </div>

            </section>

        {/if}

            {#if datasetInsights.length > 0}

                <section class="dataset-insights-card">

                <div class="chart-header">

                    <div class="chart-icon">
                        💡
                    </div>

                    <div>
                        <h2>Dataset Insights</h2>

                        <p>
                            Automatic insights from your dataset
                        </p>
                    </div>

                </div>

                <div class="dataset-insights-list">

                    {#each datasetInsights as insight}

                        <div class="dataset-insight">
                            🔹 {insight}
                        </div>

                    {/each}

                </div>

            </section>

        {/if}

        {#if chart}
            <section class="chart-card">
                <div class="chart-header">
                    <div class="chart-icon">
                        📊
                    </div>

                    <div>
                        <h2>Generated Chart</h2>
                        <p>
                            {chart.chart_type}
                        </p>
                    </div>
                </div>

                <div class="chart-image-wrapper">
                    <img
                        src={`${API_BASE}${chart.download_url}`}
                        alt={`${chart.chart_type} chart`}
                        class="chart-image"
                    />
                </div>

                <div class="chart-actions">
                    <a
                        class="download-chart"
                        href={`${API_BASE}${chart.download_url}`}
                        download
                    >
                        ⬇️ Download Chart
                    </a>
                </div>
            </section>

            {#if chartStatistics}
                <section class="statistics-card">
                    <div class="chart-header">
                        <div class="chart-icon">📈</div>

                        <div>
                            <h2>Chart Statistics</h2>
                            <p>Key statistics from your dataset</p>
                        </div>
                    </div>

                    <div class="statistics-grid">
                        {#each Object.entries(chartStatistics) as [key, value]}
                            <div class="statistics-item">
                                <span>{key.replace(/_/g, " ")}</span>

                                {#if value !== null && typeof value === "object"}
                                    <pre>{formatStatisticValue(value)}</pre>
                                {:else}
                                    <strong>{formatStatisticValue(value)}</strong>
                                {/if}
                            </div>
                        {/each}
                    </div>
                </section>
            {/if}

                {#if chartInsights.length > 0}
                    <section class="insights-card">
                        <div class="chart-header">
                            <div class="chart-icon">💡</div>

                            <div>
                                <h2>AI Insights</h2>
                                <p>What the chart tells us</p>
                            </div>
                        </div>

                        <div class="insights-list">
                            {#each chartInsights as insight}
                                <div class="insight">
                                    🔹 {insight}
                                </div>
                            {/each}
                        </div>
                    </section>
                {/if}

        {/if}

        <section class="report-card">

            <div class="report-content">

                <div class="report-icon">
                    📄
                </div>

                <div>
                    <h2>Analysis Report</h2>

                    <p>
                        Generate a PDF report containing
                        your dataset summary, data quality,
                        AI analysis and insights.
                    </p>
                </div>

            </div>

            <button
                class="report-button"
                type="button"
                onclick={generateReport}
                disabled={generatingReport}
            >

                {#if generatingReport}

                    ⏳ Generating Report...

                {:else}

                    📄 Generate & Download Report

                {/if}

            </button>

        </section>

        <section class="info-card">

            <div class="info-icon">
                💡
            </div>

            <div>

                <h2>Ask Questions Naturally</h2>

                <p>
                    You don't need to write SQL or Python.
                    Simply ask a question about your data
                    in normal language.
                </p>

            </div>

        </section>

        <div class="navigation">

            <a
                class="back-button"
                href={`/clean?dataset_id=${datasetId}`}
            >
                ← Back to Cleaning
            </a>

            <a
                class="dashboard-button"
                href="/"
            >
                Back to Dashboard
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
    flex-wrap:wrap;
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
    max-width:1200px;
    margin:auto;
    padding:45px 25px;
}

.page-heading{
    text-align:center;
    margin-bottom:35px;
}

.icon{
    font-size:50px;
}

.page-heading h2{
    font-size:40px;
    margin:10px 0;
}

.page-heading p{
    color:#64748b;
    font-size:18px;
}

.dataset-id{
    display:inline-block;
    margin-top:15px;
    padding:10px 15px;
    background:white;
    border:1px solid #e5e7eb;
    border-radius:8px;
    font-family:monospace;
    font-size:13px;
    word-break:break-all;
}

.loading{
    background:white;
    padding:60px;
    text-align:center;
    border-radius:12px;
    color:#64748b;
}

.message{
    padding:15px 20px;
    border-radius:10px;
    margin-bottom:25px;
    font-weight:600;
    text-align:center;
}

.success{
    background:#dcfce7;
    color:#166534;
}

.error{
    background:#fee2e2;
    color:#991b1b;
}

.dataset-card,
.ask-card,
.answer-card,
.info-card{
    background:white;
    border:1px solid #e5e7eb;
    border-radius:14px;
    padding:28px;
    margin-bottom:25px;
}

.section-title{
    display:flex;
    justify-content:space-between;
    align-items:center;
    margin-bottom:25px;
}

.section-title h2{
    margin:0 0 6px;
    font-size:22px;
}

.section-title p{
    margin:0;
    color:#64748b;
}

.dataset-stats{
    display:grid;
    grid-template-columns:1fr 1fr;
    gap:20px;
}

.stat{
    display:flex;
    align-items:center;
    gap:15px;
    padding:20px;
    background:#f8fafc;
    border:1px solid #e2e8f0;
    border-radius:10px;
}

.stat-icon{
    font-size:32px;
}

.stat strong{
    display:block;
    font-size:26px;
}

.stat span{
    color:#64748b;
    font-size:14px;
}

.columns{
    margin-top:25px;
}

.column-list{
    display:flex;
    flex-wrap:wrap;
    gap:8px;
    margin-top:12px;
}

.column{
    background:#f1f5f9;
    border:1px solid #cbd5e1;
    padding:7px 10px;
    border-radius:6px;
    font-size:14px;
}

.question-area{
    margin-bottom:20px;
}

.question-area label{
    display:block;
    margin-bottom:8px;
    font-weight:600;
}

textarea{
    width:100%;
    box-sizing:border-box;
    resize:vertical;
    min-height:130px;
    padding:14px;
    border:1px solid #cbd5e1;
    border-radius:8px;
    font-family:Arial,Helvetica,sans-serif;
    font-size:16px;
    color:#172033;
}

textarea:focus{
    outline:none;
    border-color:#2563eb;
}

textarea:disabled{
    background:#f8fafc;
}

.example-section{
    margin-top:20px;
}

.example-section p{
    color:#475569;
}

.examples{
    display:flex;
    flex-wrap:wrap;
    gap:10px;
}

.examples button{
    background:#f8fafc;
    border:1px solid #cbd5e1;
    color:#334155;
    padding:9px 12px;
    border-radius:7px;
    cursor:pointer;
    font-size:14px;
}

.examples button:hover:not(:disabled){
    background:#eff6ff;
    border-color:#2563eb;
    color:#2563eb;
}

.examples button:disabled{
    opacity:.5;
    cursor:not-allowed;
}

.ask-actions{
    display:flex;
    justify-content:flex-end;
    gap:12px;
    margin-top:25px;
}

.clear-button,
.ask-button{
    border:none;
    border-radius:8px;
    padding:12px 22px;
    font-size:15px;
    font-weight:600;
    cursor:pointer;
}

.clear-button{
    background:#e2e8f0;
    color:#334155;
}

.clear-button:hover:not(:disabled){
    background:#cbd5e1;
}

.ask-button{
    background:#2563eb;
    color:white;
}

.ask-button:hover:not(:disabled){
    background:#1d4ed8;
}

.clear-button:disabled,
.ask-button:disabled{
    opacity:.5;
    cursor:not-allowed;
}

.answer-card{
    border:1px solid #bfdbfe;
    background:#eff6ff;
}

.answer-header{
    display:flex;
    align-items:center;
    gap:15px;
    margin-bottom:20px;
}

.answer-icon{
    font-size:40px;
}

.answer-header h2{
    margin:0 0 5px;
}

.answer-header p{
    margin:0;
    color:#64748b;
}

.answer-content{
    background:white;
    padding:20px;
    border-radius:10px;
    border:1px solid #dbeafe;
    line-height:1.7;
    white-space:pre-wrap;
}

.info-card{
    display:flex;
    align-items:center;
    gap:20px;
    background:#f8fafc;
}

.info-icon{
    font-size:40px;
}

.info-card h2{
    margin:0 0 7px;
}

.info-card p{
    margin:0;
    color:#64748b;
    line-height:1.6;
}

.navigation{
    display:flex;
    justify-content:space-between;
    gap:15px;
    margin-top:30px;
}

.back-button,
.dashboard-button{
    text-decoration:none;
    padding:12px 20px;
    border-radius:8px;
    font-weight:600;
}

.back-button{
    background:#172033;
    color:white;
}

.back-button:hover{
    background:#334155;
}

.dashboard-button{
    background:white;
    color:#172033;
    border:1px solid #cbd5e1;
}

.dashboard-button:hover{
    background:#f1f5f9;
}

@media(max-width:800px){
    header{
        padding:20px;
    }

    main{
        padding:35px 15px;
    }

    nav{
        gap:12px;
    }

    .dataset-stats{
        grid-template-columns:1fr;
    }

    .section-title{
        flex-direction:column;
        align-items:flex-start;
        gap:10px;
    }

    .ask-actions{
        justify-content:stretch;
    }

    .clear-button,
    .ask-button{
        flex:1;
    }
}

@media(max-width:600px){
    header{
        flex-direction:column;
        gap:15px;
    }

    .page-heading h2{
        font-size:32px;
    }

    .dataset-card,
    .ask-card,
    .answer-card,
    .info-card{
        padding:20px;
    }

    .examples{
        flex-direction:column;
    }

    .examples button{
        width:100%;
        text-align:left;
    }

    .navigation{
        flex-direction:column;
    }

    .back-button,
    .dashboard-button{
        text-align:center;
    }

    .info-card{
        align-items:flex-start;
    }
}

.chart-card{
    background:white;
    border:1px solid #bfdbfe;
    border-radius:14px;
    padding:28px;
    margin-bottom:25px;
}

.chart-header{
    display:flex;
    align-items:center;
    gap:15px;
    margin-bottom:20px;
}

.chart-icon{
    font-size:40px;
}

.chart-header h2{
    margin:0 0 5px;
}

.chart-header p{
    margin:0;
    color:#64748b;
    text-transform:capitalize;
}

.chart-image-wrapper{
    width:100%;
    overflow:auto;
    text-align:center;
    background:#f8fafc;
    border-radius:10px;
    padding:15px;
    box-sizing:border-box;
}

.chart-image{
    max-width:100%;
    height:auto;
    display:block;
    margin:auto;
}

.chart-actions{
    margin-top:20px;
    text-align:right;
}

.download-chart{
    display:inline-block;
    padding:12px 20px;
    background:#2563eb;
    color:white;
    text-decoration:none;
    border-radius:8px;
    font-weight:600;
}

.download-chart:hover{
    background:#1d4ed8;
}

.statistics-card,
.insights-card{
    background:white;
    border:1px solid #e5e7eb;
    border-radius:14px;
    padding:28px;
    margin-bottom:25px;
}

.statistics-grid{
    display:grid;
    grid-template-columns:repeat(2, 1fr);
    gap:15px;
}

.statistics-item{
    background:#f8fafc;
    border:1px solid #e2e8f0;
    border-radius:10px;
    padding:18px;
}

.statistics-item span{
    display:block;
    color:#64748b;
    margin-bottom:6px;
}

.statistics-item strong{
    font-size:20px;
}

.insights-list{
    display:flex;
    flex-direction:column;
    gap:12px;
}

.insight{
    background:#f8fafc;
    border:1px solid #e2e8f0;
    border-radius:10px;
    padding:15px;
    line-height:1.5;
}

@media(max-width:600px){
    .statistics-grid{
        grid-template-columns:1fr;
    }
}

.statistics-item pre{
    margin:0;
    padding:12px;
    background:white;
    border:1px solid #e2e8f0;
    border-radius:8px;
    font-family:monospace;
    font-size:13px;
    line-height:1.5;
    white-space:pre-wrap;
    word-break:break-word;
    overflow-x:auto;
}

.statistics-item strong{
    display:block;
    font-size:20px;
    text-transform:none;
}

.statistics-item span{
    display:block;
    color:#64748b;
    margin-bottom:8px;
    text-transform:capitalize;
}

.dataset-insights-card{
    background:white;
    border:1px solid #e5e7eb;
    border-radius:14px;
    padding:28px;
    margin-bottom:25px;
}

.dataset-insights-list{
    display:flex;
    flex-direction:column;
    gap:12px;
}

.dataset-insight{
    background:#f8fafc;
    border:1px solid #e2e8f0;
    border-radius:10px;
    padding:15px;
    line-height:1.6;
}

.dataset-insight:hover{
    background:#f1f5f9;
}

.report-card {
    background: white;
    border: 1px solid #e5e7eb;
    border-radius: 14px;
    padding: 28px;
    margin-bottom: 25px;

    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 25px;
}

.report-content {
    display: flex;
    align-items: center;
    gap: 18px;
}

.report-icon {
    font-size: 42px;
}

.report-content h2 {
    margin: 0 0 6px;
    font-size: 22px;
}

.report-content p {
    margin: 0;
    color: #64748b;
    line-height: 1.6;
}

.report-button {
    border: none;
    border-radius: 8px;
    padding: 13px 22px;
    background: #2563eb;
    color: white;
    font-size: 15px;
    font-weight: 600;
    cursor: pointer;
    white-space: nowrap;
}

.report-button:hover:not(:disabled) {
    background: #1d4ed8;
}

.report-button:disabled {
    opacity: 0.6;
    cursor: not-allowed;
}

@media (max-width: 700px) {

    .report-card {
        flex-direction: column;
        align-items: stretch;
    }

    .report-button {
        width: 100%;
    }
}

</style>
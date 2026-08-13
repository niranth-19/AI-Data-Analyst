<script lang="ts">

    const API_BASE = "http://127.0.0.1:8000";

    type HistoryRecord = {
        id: number;
        history_id: string;
        dataset_name: string;
        action: string;
        details: string;
        timestamp: string;
    };

    let history = $state<HistoryRecord[]>([]);
    let loading = $state(true);
    let errorMessage = $state("");

    // =====================================================
    // LOAD HISTORY
    // =====================================================

    async function loadHistory() {

        loading = true;
        errorMessage = "";

        try {

            const response = await fetch(
                `${API_BASE}/history/`
            );

            if (!response.ok) {

                throw new Error(
                    `Server returned ${response.status}`
                );
            }

            const data = await response.json();

            if (!data.success) {

                errorMessage =
                    data.message ??
                    "Unable to load history.";

                return;
            }

            history = data.history ?? [];

        } catch (error) {

            console.error(
                "History loading error:",
                error
            );

            if (error instanceof Error) {

                errorMessage = error.message;

            } else {

                errorMessage =
                    "Unable to connect to FastAPI.";
            }

        } finally {

            loading = false;
        }
    }


    // =====================================================
    // PARSE DETAILS
    // =====================================================

    function getDetails(record: HistoryRecord) {

        try {

            return JSON.parse(
                record.details
            );

        } catch {

            return {
                response: record.details
            };
        }
    }


    // =====================================================
    // PAGE LOAD
    // =====================================================

    loadHistory();

</script>


<svelte:head>

    <title>Analysis History - AI Data Analyst</title>

</svelte:head>


<!-- =====================================================
     HEADER
===================================================== -->

<header>

    <div>

        <h1>
            AI Data Analyst
        </h1>

        <p>
            Saved Analysis History
        </p>

    </div>


    <nav>

        <a href="/">
            Dashboard
        </a>

        <a href="/history">
            History
        </a>

    </nav>

</header>


<!-- =====================================================
     MAIN
===================================================== -->

<main>

    <section class="page-heading">

        <div class="icon">
            📜
        </div>

        <h2>
            Analysis History
        </h2>

        <p>
            View your previous AI analyses and charts.
        </p>

    </section>


    <!-- =================================================
         LOADING
    ================================================== -->

    {#if loading}

        <div class="status-card">

            <div class="loading-icon">
                ⏳
            </div>

            <h3>
                Loading history...
            </h3>

            <p>
                Retrieving your saved analyses.
            </p>

        </div>


    {:else if errorMessage}

        <!-- =============================================
             ERROR
        ============================================== -->

        <div class="status-card error-card">

            <div class="loading-icon">
                ⚠️
            </div>

            <h3>
                Unable to load history
            </h3>

            <p>
                {errorMessage}
            </p>

            <button
                type="button"
                onclick={loadHistory}
            >
                Try Again
            </button>

        </div>


    {:else if history.length === 0}

        <!-- =============================================
             EMPTY
        ============================================== -->

        <div class="status-card">

            <div class="loading-icon">
                📭
            </div>

            <h3>
                No Analysis History
            </h3>

            <p>
                Your saved analyses will appear here.
            </p>

            <a
                class="analysis-button"
                href="/"
            >
                Start Analysis
            </a>

        </div>


    {:else}

        <!-- =============================================
             SUMMARY
        ============================================== -->

        <section class="summary-card">

            <div>

                <span>
                    Total Saved Analyses
                </span>

                <strong>
                    {history.length}
                </strong>

            </div>

            <div class="summary-icon">
                📊
            </div>

        </section>


        <!-- =============================================
             HISTORY LIST
        ============================================== -->

        <section class="history-list">

            {#each history as record}

                {@const details = getDetails(record)}

                <article class="history-card">

                    <!-- ---------------------------------
                         CARD HEADER
                    ---------------------------------- -->

                    <div class="history-header">

                        <div class="history-title">

                            {#if record.action === "Chart Analysis"}

                                <div class="history-icon chart">
                                    📊
                                </div>

                            {:else if record.action === "Report Generated"}

                                <div class="history-icon report">
                                    📄
                                </div>

                            {:else}

                                <div class="history-icon ai">
                                    🤖
                                </div>

                            {/if}


                            <div>

                                <h3>
                                    {record.action}
                                </h3>

                                <p>
                                    {record.timestamp}
                                </p>

                            </div>

                        </div>


                        <span class="badge">

                            {record.action}

                        </span>

                    </div>


                    <!-- ---------------------------------
                         DATASET
                    ---------------------------------- -->

                    <div class="dataset-info">

                        <span>
                            Dataset
                        </span>

                        <strong>
                            {record.dataset_name}
                        </strong>

                    </div>


                    <!-- ---------------------------------
                         QUESTION
                    ---------------------------------- -->

                    {#if details.question}

                        <div class="question-box">

                            <span>
                                Question
                            </span>

                            <p>
                                {details.question}
                            </p>

                        </div>

                    {/if}


                    <!-- ---------------------------------
                         TEXT ANSWER
                    ---------------------------------- -->

                    {#if details.response}

                        <div class="answer-box">

                            <span>
                                AI Answer
                            </span>

                            <p>
                                {details.response}
                            </p>

                        </div>

                    {/if}


                    <!-- ---------------------------------
                         CHART INFORMATION
                    ---------------------------------- -->

                    {#if details.type === "chart"}

                        <div class="chart-details">

                            <div>

                                <span>
                                    Chart Type
                                </span>

                                <strong>
                                    {details.chart_type ?? "N/A"}
                                </strong>

                            </div>


                            <div>

                                <span>
                                    X Column
                                </span>

                                <strong>
                                    {details.x_column ?? "N/A"}
                                </strong>

                            </div>


                            <div>

                                <span>
                                    Y Column
                                </span>

                                <strong>
                                    {details.y_column ?? "Count"}
                                </strong>

                            </div>

                        </div>

                    {/if}


                    <!-- ---------------------------------
                         REPORT
                    ---------------------------------- -->

                    {#if record.action === "Report Generated"}

                        <div class="answer-box">

                            <span>
                                Report
                            </span>

                            <p>
                                {record.details}
                            </p>

                        </div>

                    {/if}

                </article>

            {/each}

        </section>

    {/if}


    <!-- =================================================
         BACK BUTTON
    ================================================== -->

    <div class="navigation">

        <a
            class="back-button"
            href="/"
        >
            ← Back to Dashboard
        </a>

    </div>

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

        margin: 6px 0 0;

        color: #64748b;
    }


    nav {

        display: flex;

        gap: 25px;
    }


    nav a {

        text-decoration: none;

        color: #172033;

        font-weight: 600;
    }


    nav a:hover {

        color: #2563eb;
    }


    main {

        max-width: 1100px;

        margin: auto;

        padding: 45px 25px;
    }


    .page-heading {

        text-align: center;

        margin-bottom: 35px;
    }


    .icon {

        font-size: 50px;
    }


    .page-heading h2 {

        font-size: 40px;

        margin: 10px 0;
    }


    .page-heading p {

        color: #64748b;

        font-size: 18px;
    }


    /* STATUS */

    .status-card {

        background: white;

        border:
            1px solid #e5e7eb;

        border-radius: 14px;

        padding: 60px 30px;

        text-align: center;
    }


    .loading-icon {

        font-size: 45px;

        margin-bottom: 15px;
    }


    .status-card h3 {

        margin: 10px 0;

        font-size: 22px;
    }


    .status-card p {

        color: #64748b;
    }


    .error-card {

        border-color: #fecaca;

        background: #fffafa;
    }


    .error-card button {

        margin-top: 15px;

        padding: 11px 20px;

        border: none;

        border-radius: 8px;

        background: #2563eb;

        color: white;

        font-weight: 600;

        cursor: pointer;
    }


    .analysis-button {

        display: inline-block;

        margin-top: 15px;

        padding: 12px 20px;

        background: #2563eb;

        color: white;

        text-decoration: none;

        border-radius: 8px;

        font-weight: 600;
    }


    /* SUMMARY */

    .summary-card {

        display: flex;

        justify-content: space-between;

        align-items: center;

        background: white;

        border:
            1px solid #e5e7eb;

        border-radius: 14px;

        padding: 25px;

        margin-bottom: 25px;
    }


    .summary-card span {

        display: block;

        color: #64748b;

        margin-bottom: 5px;
    }


    .summary-card strong {

        font-size: 32px;
    }


    .summary-icon {

        font-size: 45px;
    }


    /* HISTORY CARD */

    .history-list {

        display: flex;

        flex-direction: column;

        gap: 20px;
    }


    .history-card {

        background: white;

        border:
            1px solid #e5e7eb;

        border-radius: 14px;

        padding: 25px;
    }


    .history-header {

        display: flex;

        justify-content: space-between;

        align-items: center;

        gap: 20px;

        margin-bottom: 20px;
    }


    .history-title {

        display: flex;

        align-items: center;

        gap: 15px;
    }


    .history-icon {

        width: 50px;

        height: 50px;

        display: flex;

        align-items: center;

        justify-content: center;

        border-radius: 10px;

        font-size: 26px;
    }


    .history-icon.ai {

        background: #eff6ff;
    }


    .history-icon.chart {

        background: #f0fdf4;
    }


    .history-icon.report {

        background: #fff7ed;
    }


    .history-title h3 {

        margin: 0 0 5px;

        font-size: 20px;
    }


    .history-title p {

        margin: 0;

        color: #64748b;

        font-size: 14px;
    }


    .badge {

        background: #eff6ff;

        color: #2563eb;

        padding: 7px 12px;

        border-radius: 20px;

        font-size: 12px;

        font-weight: 600;
    }


    /* DATASET */

    .dataset-info {

        background: #f8fafc;

        border:
            1px solid #e2e8f0;

        border-radius: 9px;

        padding: 15px;

        margin-bottom: 15px;
    }


    .dataset-info span,
    .question-box span,
    .answer-box span,
    .chart-details span {

        display: block;

        color: #64748b;

        font-size: 13px;

        margin-bottom: 6px;
    }


    .dataset-info strong {

        font-family: monospace;

        font-size: 13px;

        word-break: break-all;
    }


    /* QUESTION */

    .question-box {

        background: #eff6ff;

        border:
            1px solid #bfdbfe;

        border-radius: 9px;

        padding: 15px;

        margin-bottom: 15px;
    }


    .question-box p {

        margin: 0;

        font-weight: 600;

        line-height: 1.5;
    }


    /* ANSWER */

    .answer-box {

        background: #f8fafc;

        border:
            1px solid #e2e8f0;

        border-radius: 9px;

        padding: 15px;

        margin-bottom: 15px;
    }


    .answer-box p {

        margin: 0;

        line-height: 1.6;

        white-space: pre-wrap;
    }


    /* CHART */

    .chart-details {

        display: grid;

        grid-template-columns:
            repeat(3, 1fr);

        gap: 12px;

        margin-top: 15px;
    }


    .chart-details > div {

        background: #f8fafc;

        border:
            1px solid #e2e8f0;

        border-radius: 9px;

        padding: 15px;
    }


    .chart-details strong {

        text-transform: capitalize;
    }


    /* NAVIGATION */

    .navigation {

        margin-top: 30px;
    }


    .back-button {

        display: inline-block;

        padding: 12px 20px;

        background: #172033;

        color: white;

        text-decoration: none;

        border-radius: 8px;

        font-weight: 600;
    }


    .back-button:hover {

        background: #334155;
    }


    /* MOBILE */

    @media(max-width: 700px) {

        header {

            flex-direction: column;

            gap: 15px;

            padding: 20px;
        }


        main {

            padding:
                35px 15px;
        }


        .page-heading h2 {

            font-size: 32px;
        }


        .history-header {

            flex-direction: column;

            align-items: flex-start;
        }


        .chart-details {

            grid-template-columns: 1fr;
        }

    }

</style>
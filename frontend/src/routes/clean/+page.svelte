<script lang="ts">
    import { page } from "$app/state";
    import { onMount } from "svelte";

    type Suggestion = {
        type: string;
        column?: string;
        count?: number;
        recommendation: string;
    };

    type ApiResponse = {
        success?: boolean;
        message?: string;
        suggestions?: Suggestion[];
    };

    let datasetId = $state("");

    let loading = $state(true);
    let processing = $state(false);

    let message = $state("");
    let messageSuccess = $state(false);

    let applyingSuggestion = $state<string | null>(null);

    let totalRows = $state(0);
    let totalColumns = $state(0);
    let duplicateRows = $state(0);
    let missingValues = $state(0);

    let columnNames = $state<string[]>([]);

    let suggestions = $state<Suggestion[]>([]);

    let fillValue = $state("");

    let selectedOldColumn = $state("");
    let newColumnName = $state("");

    let selectedTypeColumn = $state("");
    let selectedDataType = $state("str");


    const API_BASE = "http://127.0.0.1:8000";


    function getDatasetId(): string {
        return page.url.searchParams.get("dataset_id") ?? "";
    }


    function showSuccess(messageText: string) {
        message = messageText;
        messageSuccess = true;
    }


    function showError(messageText: string) {
        message = messageText;
        messageSuccess = false;
    }


    function clearMessage() {
        message = "";
    }


    async function loadDatasetInfo() {
        if (!datasetId) {
            showError("Dataset ID is missing.");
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
                throw new Error(
                    data.message ||
                    "Unable to load dataset information."
                );
            }

            totalRows = Number(
                data.total_rows ?? 0
            );

            totalColumns = Number(
                data.total_columns ?? 0
            );

            duplicateRows = Number(
                data.duplicate_rows ?? 0
            );

            missingValues = Object.values(
                data.missing_values ?? {}
            ).reduce(
                (total: number, value: unknown) =>
                    total + Number(value ?? 0),
                0
            );

            columnNames =
                data.column_names ?? [];

        } catch (error) {
            console.error(
                "Dataset information error:",
                error
            );

            if (error instanceof Error) {
                showError(error.message);
            } else {
                showError(
                    "Unable to load dataset information."
                );
            }
        }
    }


    async function loadSuggestions() {
        if (!datasetId) {
            suggestions = [];
            return;
        }

        try {
            const response = await fetch(
                `${API_BASE}/clean/suggestions?dataset_id=${encodeURIComponent(datasetId)}`,
                {
                    method: "POST"
                }
            );

            if (!response.ok) {
                throw new Error(
                    `Server returned ${response.status}`
                );
            }

            const data: ApiResponse =
                await response.json();

            if (data.success) {
                suggestions =
                    data.suggestions ?? [];
            } else {
                suggestions = [];

                if (data.message) {
                    showError(data.message);
                }
            }

        } catch (error) {
            console.error(
                "Suggestions error:",
                error
            );

            suggestions = [];

            if (error instanceof Error) {
                showError(error.message);
            } else {
                showError(
                    "Unable to load cleaning suggestions."
                );
            }
        }
    }


    async function loadPage() {
        loading = true;

        clearMessage();

        await loadDatasetInfo();

        await loadSuggestions();

        loading = false;
    }


    async function refreshAfterCleaning() {
        await loadDatasetInfo();

        await loadSuggestions();
    }


    async function callCleaningAPI(
        url: string
    ) {
        if (processing) {
            return;
        }

        processing = true;

        clearMessage();

        try {
            const response = await fetch(
                url,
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

            if (data.success === false) {
                showError(
                    data.message ??
                    "Cleaning operation failed."
                );

                return;
            }

            showSuccess(
                data.message ??
                "Cleaning completed successfully."
            );

            await refreshAfterCleaning();

        } catch (error) {
            console.error(
                "Cleaning API error:",
                error
            );

            if (error instanceof Error) {
                showError(error.message);
            } else {
                showError(
                    "Unable to connect to FastAPI."
                );
            }

        } finally {
            processing = false;
        }
    }


    async function applySuggestion(
        suggestion: Suggestion
    ) {
        if (!datasetId) {
            showError(
                "Dataset ID is missing."
            );
            return;
        }

        if (processing) {
            return;
        }

        const suggestionKey =
            `${suggestion.type}-${suggestion.column ?? ""}`;

        applyingSuggestion =
            suggestionKey;

        processing = true;

        clearMessage();

        try {
            const params =
                new URLSearchParams();

            params.set(
                "dataset_id",
                datasetId
            );

            params.set(
                "suggestion_type",
                suggestion.type
            );

            if (suggestion.column) {
                params.set(
                    "column",
                    suggestion.column
                );
            }

            const response = await fetch(
                `${API_BASE}/clean/apply-suggestion?${params.toString()}`,
                {
                    method: "POST"
                }
            );

            if (!response.ok) {
                throw new Error(
                    `Server returned ${response.status}`
                );
            }

            const data =
                await response.json();

            if (data.success === false) {
                showError(
                    data.message ??
                    "Unable to apply suggestion."
                );

                return;
            }

            showSuccess(
                data.message ??
                "Suggestion applied successfully."
            );

            await loadDatasetInfo();

            await loadSuggestions();

        } catch (error) {
            console.error(
                "Apply suggestion error:",
                error
            );

            if (error instanceof Error) {
                showError(error.message);
            } else {
                showError(
                    "Unable to apply cleaning suggestion."
                );
            }

        } finally {
            processing = false;

            applyingSuggestion = null;
        }
    }


    async function removeDuplicates() {
        if (!datasetId) {
            return;
        }

        await callCleaningAPI(
            `${API_BASE}/clean/remove-duplicates?dataset_id=${encodeURIComponent(datasetId)}`
        );
    }


    async function fillMissingValues() {
        if (!datasetId) {
            return;
        }

        if (fillValue.trim() === "") {
            showError(
                "Please enter a value to fill missing cells."
            );

            return;
        }

        await callCleaningAPI(
            `${API_BASE}/clean/fill-missing?dataset_id=${encodeURIComponent(datasetId)}&value=${encodeURIComponent(fillValue)}`
        );

        if (messageSuccess) {
            fillValue = "";
        }
    }


    async function dropMissingRows() {
        if (!datasetId) {
            return;
        }

        const confirmed = confirm(
            "Are you sure you want to remove rows containing missing values?"
        );

        if (!confirmed) {
            return;
        }

        await callCleaningAPI(
            `${API_BASE}/clean/drop-missing?dataset_id=${encodeURIComponent(datasetId)}`
        );
    }


    async function renameColumn() {
        if (!datasetId) {
            return;
        }

        if (
            selectedOldColumn === "" ||
            newColumnName.trim() === ""
        ) {
            showError(
                "Please select a column and enter a new name."
            );

            return;
        }

        await callCleaningAPI(
            `${API_BASE}/clean/rename-column?dataset_id=${encodeURIComponent(datasetId)}&old_name=${encodeURIComponent(selectedOldColumn)}&new_name=${encodeURIComponent(newColumnName)}`
        );

        if (messageSuccess) {
            selectedOldColumn = "";
            newColumnName = "";
        }
    }


    async function changeDataType() {
        if (!datasetId) {
            return;
        }

        if (selectedTypeColumn === "") {
            showError(
                "Please select a column."
            );

            return;
        }

        await callCleaningAPI(
            `${API_BASE}/clean/change-datatype?dataset_id=${encodeURIComponent(datasetId)}&column_name=${encodeURIComponent(selectedTypeColumn)}&new_type=${encodeURIComponent(selectedDataType)}`
        );
    }


    function getSuggestionIcon(
        type: string
    ): string {
        switch (type) {
            case "duplicates":
                return "🔁";

            case "missing_values":
                return "⚠️";

            case "empty_column":
                return "🗑️";

            case "whitespace":
                return "✂️";

            case "text_standardization":
                return "🔤";

            case "datatype":
                return "🔄";

            case "date_conversion":
                return "📅";

            default:
                return "💡";
        }
    }


    function formatSuggestionType(
        type: string
    ): string {
        return type
            .replaceAll("_", " ")
            .replace(
                /\b\w/g,
                (letter) =>
                    letter.toUpperCase()
            );
    }


    function canApplySuggestion(
        suggestion: Suggestion
    ): boolean {
        const supportedTypes = [
            "duplicates",
            "missing_values",
            "empty_column",
            "whitespace",
            "text_standardization",
            "datatype",
            "date_conversion"
        ];

        return supportedTypes.includes(
            suggestion.type
        );
    }


    function isApplying(
        suggestion: Suggestion
    ): boolean {
        const suggestionKey =
            `${suggestion.type}-${suggestion.column ?? ""}`;

        return (
            applyingSuggestion ===
            suggestionKey
        );
    }


    onMount(() => {
        datasetId = getDatasetId();

        loadPage();
    });
</script>

<svelte:head>
    <title>
        Data Cleaning - AI Data Analyst
    </title>
</svelte:head>


<header>

    <div>

        <h1>
            AI Data Analyst
        </h1>

        <p>
            Clean and prepare your dataset for analysis
        </p>

    </div>


    <nav>

        <a href="/">
            Dashboard
        </a>

        <a
            href={`/preview?dataset_id=${datasetId}`}
        >
            Preview
        </a>

        <a href="/history">
            History
        </a>

    </nav>

</header>


<main>

    <section class="page-heading">

        <div class="icon">
            🧹
        </div>

        <h2>
            Data Cleaning
        </h2>

        <p>
            Detect and fix common data quality
            problems before analysis.
        </p>

        {#if datasetId}

            <div class="dataset-id">

                Dataset ID:

                <strong>
                    {datasetId}
                </strong>

            </div>

        {/if}

    </section>


    {#if loading}

        <div class="loading">

            <div class="loading-spinner">
                ⏳
            </div>

            Loading dataset information...

        </div>


    {:else}

        <section class="stats">

            <div class="stat-card">

                <div class="stat-icon">
                    📊
                </div>

                <div>

                    <strong>
                        {totalRows}
                    </strong>

                    <span>
                        Total Rows
                    </span>

                </div>

            </div>


            <div class="stat-card">

                <div class="stat-icon">
                    📋
                </div>

                <div>

                    <strong>
                        {totalColumns}
                    </strong>

                    <span>
                        Total Columns
                    </span>

                </div>

            </div>


            <div class="stat-card">

                <div class="stat-icon">
                    ⚠️
                </div>

                <div>

                    <strong>
                        {missingValues}
                    </strong>

                    <span>
                        Missing Values
                    </span>

                </div>

            </div>


            <div class="stat-card">

                <div class="stat-icon">
                    🔁
                </div>

                <div>

                    <strong>
                        {duplicateRows}
                    </strong>

                    <span>
                        Duplicate Rows
                    </span>

                </div>

            </div>

        </section>


        {#if message}

            <div
                class="message"
                class:success={messageSuccess}
                class:error={!messageSuccess}
            >

                <span>

                    {#if messageSuccess}
                        ✅
                    {:else}
                        ❌
                    {/if}

                </span>

                {message}

            </div>

        {/if}


        <section class="card">

            <div class="section-title">

                <div>

                    <h2>
                        💡 Cleaning Suggestions
                    </h2>

                    <p>
                        Automatically detected
                        data quality issues.
                    </p>

                </div>


                <span class="badge">

                    {suggestions.length}

                    {suggestions.length === 1
                        ? "Suggestion"
                        : "Suggestions"}

                </span>

            </div>


            {#if suggestions.length === 0}

                <div class="empty">

                    <div class="empty-icon">
                        ✅
                    </div>

                    <h3>
                        No cleaning issues detected
                    </h3>

                    <p>
                        Your dataset currently
                        looks clean.
                    </p>

                </div>


            {:else}

                <div class="suggestions">

                    {#each suggestions as suggestion}

                        <div class="suggestion">

                            <div class="suggestion-icon">

                                {getSuggestionIcon(
                                    suggestion.type
                                )}

                            </div>


                            <div class="suggestion-content">

                                <div
                                    class="suggestion-header"
                                >

                                    <strong>
                                        {formatSuggestionType(
                                            suggestion.type
                                        )}
                                    </strong>


                                    {#if suggestion.column}

                                        <span
                                            class="column-badge"
                                        >
                                            {suggestion.column}
                                        </span>

                                    {/if}


                                    {#if suggestion.count !== undefined}

                                        <span
                                            class="count-badge"
                                        >
                                            {suggestion.count}
                                        </span>

                                    {/if}

                                </div>


                                <p>
                                    {suggestion.recommendation}
                                </p>


                                {#if canApplySuggestion(
                                    suggestion
                                )}

                                    <div
                                        class="suggestion-action"
                                    >

                                        <button
                                            class="apply-button"
                                            onclick={() =>
                                                applySuggestion(
                                                    suggestion
                                                )
                                            }
                                            disabled={
                                                processing
                                            }
                                        >

                                            {#if isApplying(
                                                suggestion
                                            )}

                                                ⏳ Applying...

                                            {:else}

                                                ✨ Apply Suggestion

                                            {/if}

                                        </button>

                                    </div>

                                {/if}

                            </div>

                        </div>

                    {/each}

                </div>

            {/if}

        </section>


        <section class="card">

            <div class="section-title">

                <div>

                    <h2>
                        🔁 Duplicate Rows
                    </h2>

                    <p>
                        Remove identical duplicate
                        rows from your dataset.
                    </p>

                </div>

            </div>


            <div class="action-row">

                <div class="action-info">

                    <strong>
                        {duplicateRows}
                    </strong>

                    duplicate
                    {duplicateRows === 1
                        ? "row"
                        : "rows"}
                    detected.

                </div>


                <button
                    onclick={removeDuplicates}
                    disabled={
                        processing ||
                        duplicateRows === 0
                    }
                >

                    {#if processing}
                        Processing...
                    {:else}
                        Remove Duplicates
                    {/if}

                </button>

            </div>

        </section>


        <section class="card">

            <div class="section-title">

                <div>

                    <h2>
                        ⚠️ Missing Values
                    </h2>

                    <p>
                        Choose how to handle
                        missing values.
                    </p>

                </div>

            </div>


            <div class="clean-form">

                <div class="input-area">

                    <label for="fill-value">
                        Value to use for missing cells
                    </label>

                    <input
                        id="fill-value"
                        type="text"
                        bind:value={fillValue}
                        placeholder="Example: 0 or Unknown"
                    />

                </div>


                <button
                    onclick={fillMissingValues}
                    disabled={
                        processing ||
                        missingValues === 0
                    }
                >

                    Fill Missing Values

                </button>

            </div>


            <div class="divider"></div>


            <div class="action-row">

                <div>

                    <strong>
                        Remove rows
                    </strong>

                    containing missing
                    values.

                </div>


                <button
                    class="danger"
                    onclick={dropMissingRows}
                    disabled={
                        processing ||
                        missingValues === 0
                    }
                >

                    Drop Missing Rows

                </button>

            </div>

        </section>

        <section class="card">

            <div class="section-title">

                <div>

                    <h2>
                        ✏️ Rename Column
                    </h2>

                    <p>
                        Change the name of an
                        existing column.
                    </p>

                </div>

            </div>


            <div class="form-grid">

                <div class="form-group">

                    <label for="existing-column">
                        Existing Column
                    </label>

                    <select
                        id="existing-column"
                        bind:value={selectedOldColumn}
                    >

                        <option value="">
                            Select column
                        </option>

                        {#each columnNames as column}

                            <option value={column}>
                                {column}
                            </option>

                        {/each}

                    </select>

                </div>


                <div class="form-group">

                    <label for="new-column-name">
                        New Column Name
                    </label>

                    <input
                        id="new-column-name"
                        type="text"
                        bind:value={newColumnName}
                        placeholder="Enter new name"
                    />

                </div>

            </div>


            <button
                onclick={renameColumn}
                disabled={processing}
            >

                Rename Column

            </button>

        </section>


        <section class="card">

            <div class="section-title">

                <div>

                    <h2>
                        🔄 Change Data Type
                    </h2>

                    <p>
                        Convert a column to
                        another data type.
                    </p>

                </div>

            </div>


            <div class="form-grid">

                <div class="form-group">

                    <label for="type-column">
                        Column
                    </label>

                    <select
                        id="type-column"
                        bind:value={selectedTypeColumn}
                    >

                        <option value="">
                            Select column
                        </option>

                        {#each columnNames as column}

                            <option value={column}>
                                {column}
                            </option>

                        {/each}

                    </select>

                </div>


                <div class="form-group">

                    <label for="data-type">
                        New Data Type
                    </label>

                    <select
                        id="data-type"
                        bind:value={selectedDataType}
                    >

                        <option value="str">
                            String
                        </option>

                        <option value="int">
                            Integer
                        </option>

                        <option value="float">
                            Float
                        </option>

                        <option value="datetime">
                            Date & Time
                        </option>

                    </select>

                </div>

            </div>


            <button
                onclick={changeDataType}
                disabled={
                    processing ||
                    selectedTypeColumn === ""
                }
            >

                Change Data Type

            </button>

        </section>


        <section class="analysis-section">
            <div class="analysis-icon">
                🤖
            </div>

            <div class="analysis-content">
                <h2>Ready for AI Analysis?</h2>

                <p>
                    You can continue with your current dataset.
                    Cleaning suggestions are optional.
                </p>
            </div>

            <a
                class="analysis-button"
                href={`/analysis?dataset_id=${encodeURIComponent(datasetId)}`}
            >
                ✨ Continue to AI Analysis
            </a>
        </section>

        <section class="final-card">

            <div class="final-icon">
                ✨
            </div>


            <div>

                <h2>
                    Dataset Cleaning Status
                </h2>

                <p>
                    Your changes are applied
                    directly to the selected dataset.
                </p>


                <div class="final-stats">

                    <span>
                        Rows:
                        <strong>
                            {totalRows}
                        </strong>
                    </span>


                    <span>
                        Columns:
                        <strong>
                            {totalColumns}
                        </strong>
                    </span>


                    <span>
                        Missing:
                        <strong>
                            {missingValues}
                        </strong>
                    </span>


                    <span>
                        Duplicates:
                        <strong>
                            {duplicateRows}
                        </strong>
                    </span>

                </div>

            </div>

        </section>


        <div class="navigation">

            <a
                class="back-button"
                href={`/preview?dataset_id=${datasetId}`}
            >
                ← Back to Preview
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
        max-width: 1200px;
        margin: auto;
        padding: 45px 25px;
    }


    .page-heading {
        text-align: center;
        margin-bottom: 35px;
    }


    .icon {
        font-size: 48px;
    }


    .page-heading h2 {
        font-size: 40px;
        margin: 10px 0;
    }


    .page-heading p {
        color: #64748b;
        font-size: 18px;
    }


    .dataset-id {
        display: inline-block;
        margin-top: 15px;
        padding: 10px 15px;
        background: white;
        border: 1px solid #e5e7eb;
        border-radius: 8px;
        font-family: monospace;
        font-size: 13px;
        word-break: break-all;
    }


    .loading {
        text-align: center;
        padding: 80px;
        font-size: 18px;
        color: #64748b;
        background: white;
        border: 1px solid #e5e7eb;
        border-radius: 14px;
    }


    .loading-spinner {
        font-size: 32px;
        margin-bottom: 10px;
    }


    .stats {
        display: grid;
        grid-template-columns:
            repeat(4, 1fr);
        gap: 20px;
        margin-bottom: 25px;
    }


    .stat-card {
        display: flex;
        align-items: center;
        gap: 15px;
        background: white;
        padding: 22px;
        border-radius: 12px;
        border: 1px solid #e5e7eb;
    }


    .stat-icon {
        font-size: 30px;
    }


    .stat-card strong {
        display: block;
        font-size: 26px;
    }


    .stat-card span {
        color: #64748b;
        font-size: 14px;
    }


    .message {
        padding: 15px 20px;
        border-radius: 10px;
        margin-bottom: 25px;
        font-weight: 600;
        text-align: center;
        display: flex;
        justify-content: center;
        align-items: center;
        gap: 8px;
    }


    .success {
        background: #dcfce7;
        color: #166534;
    }


    .error {
        background: #fee2e2;
        color: #991b1b;
    }


    .card {
        background: white;
        border: 1px solid #e5e7eb;
        border-radius: 14px;
        padding: 28px;
        margin-bottom: 25px;
    }


    .section-title {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 20px;
        margin-bottom: 25px;
    }


    .section-title h2 {
        margin: 0 0 6px;
        font-size: 22px;
    }


    .section-title p {
        margin: 0;
        color: #64748b;
    }


    .badge {
        background: #eff6ff;
        color: #2563eb;
        padding: 8px 12px;
        border-radius: 20px;
        font-size: 13px;
        font-weight: 600;
        white-space: nowrap;
    }


    .suggestions {
        display: flex;
        flex-direction: column;
        gap: 12px;
    }


    .suggestion {
        display: flex;
        gap: 15px;
        padding: 18px;
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 10px;
    }


    .suggestion:hover {
        border-color: #bfdbfe;
        box-shadow:
            0 3px 10px
            rgba(15, 23, 42, 0.05);
    }


    .suggestion-icon {
        font-size: 25px;
        flex-shrink: 0;
        padding-top: 2px;
    }


    .suggestion-content {
        flex: 1;
        min-width: 0;
    }


    .suggestion-header {
        display: flex;
        align-items: center;
        flex-wrap: wrap;
        gap: 8px;
    }


    .suggestion-header strong {
        text-transform: capitalize;
        font-size: 16px;
    }


    .suggestion-content p {
        margin: 7px 0 0;
        color: #64748b;
        line-height: 1.5;
    }


    .column-badge,
    .count-badge {
        padding: 4px 8px;
        border-radius: 5px;
        font-size: 12px;
        background: white;
        border: 1px solid #cbd5e1;
    }


    .count-badge {
        background: #fef3c7;
        color: #92400e;
        border-color: #fde68a;
    }


    .suggestion-action {
        margin-top: 14px;
    }


    .apply-button {
        background: #2563eb;
        color: white;
        border: none;
        border-radius: 7px;
        padding: 9px 15px;
        font-size: 13px;
        font-weight: 600;
        cursor: pointer;
    }


    .apply-button:hover:not(:disabled) {
        background: #1d4ed8;
    }


    .apply-button:disabled {
        opacity: 0.6;
        cursor: not-allowed;
    }


    .empty {
        text-align: center;
        padding: 35px;
        color: #64748b;
    }


    .empty-icon {
        font-size: 40px;
    }


    .empty h3 {
        color: #172033;
        margin: 10px 0;
    }


    .empty p {
        margin: 0;
    }


    .action-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 20px;
    }


    .action-info {
        color: #475569;
    }


    .action-info strong {
        color: #172033;
        font-size: 20px;
    }


    button {
        border: none;
        border-radius: 8px;
        padding: 12px 20px;
        background: #2563eb;
        color: white;
        font-size: 15px;
        font-weight: 600;
        cursor: pointer;
    }


    button:hover:not(:disabled) {
        background: #1d4ed8;
    }


    button:disabled {
        opacity: 0.5;
        cursor: not-allowed;
    }


    button.danger {
        background: #dc2626;
    }


    button.danger:hover:not(:disabled) {
        background: #b91c1c;
    }


    .clean-form {
        display: flex;
        align-items: end;
        gap: 15px;
    }


    .input-area {
        flex: 1;
    }


    .clean-form label,
    .form-group label {
        display: block;
        margin-bottom: 7px;
        font-weight: 600;
        font-size: 14px;
    }


    input,
    select {
        width: 100%;
        box-sizing: border-box;
        padding: 11px 12px;
        border: 1px solid #cbd5e1;
        border-radius: 7px;
        font-size: 15px;
        background: white;
    }


    input:focus,
    select:focus {
        outline: none;
        border-color: #2563eb;
        box-shadow:
            0 0 0 2px
            rgba(37, 99, 235, 0.1);
    }


    .divider {
        height: 1px;
        background: #e5e7eb;
        margin: 25px 0;
    }


    .form-grid {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 20px;
        margin-bottom: 20px;
    }


    .form-group {
        min-width: 0;
    }


    .final-card {
        display: flex;
        align-items: center;
        gap: 20px;
        background: #eff6ff;
        border: 1px solid #bfdbfe;
        border-radius: 14px;
        padding: 25px;
        margin-top: 25px;
    }


    .final-icon {
        font-size: 45px;
        flex-shrink: 0;
    }


    .final-card h2 {
        margin: 0 0 7px;
    }


    .final-card p {
        color: #475569;
        margin: 0 0 15px;
    }


    .final-stats {
        display: flex;
        flex-wrap: wrap;
        gap: 15px;
    }


    .final-stats span {
        background: white;
        padding: 8px 12px;
        border-radius: 6px;
        font-size: 14px;
    }


    .navigation {
        display: flex;
        justify-content: space-between;
        margin-top: 35px;
        gap: 15px;
    }


    .back-button,
    .dashboard-button {
        text-decoration: none;
        padding: 12px 20px;
        border-radius: 8px;
        font-weight: 600;
        display: inline-block;
    }


    .back-button {
        background: #172033;
        color: white;
    }


    .back-button:hover {
        background: #0f172a;
    }


    .dashboard-button {
        background: white;
        color: #172033;
        border: 1px solid #cbd5e1;
    }


    .dashboard-button:hover {
        background: #f8fafc;
    }


    @media (max-width: 800px) {

        .stats {
            grid-template-columns: 1fr 1fr;
        }

        .form-grid {
            grid-template-columns: 1fr;
        }

        .clean-form {
            flex-direction: column;
            align-items: stretch;
        }

        .section-title {
            align-items: flex-start;
        }

    }


    @media (max-width: 500px) {

        header {
            flex-direction: column;
            gap: 15px;
            padding: 20px;
        }

        nav {
            gap: 15px;
        }

        main {
            padding: 30px 15px;
        }

        .stats {
            grid-template-columns: 1fr;
        }

        .page-heading h2 {
            font-size: 32px;
        }

        .section-title {
            flex-direction: column;
            align-items: flex-start;
        }

        .action-row {
            flex-direction: column;
            align-items: stretch;
        }

        .suggestion {
            gap: 10px;
            padding: 15px;
        }

        .suggestion-action {
            width: 100%;
        }

        .apply-button {
            width: 100%;
        }

        .navigation {
            flex-direction: column;
            gap: 12px;
        }

        .navigation a {
            text-align: center;
        }

        .final-card {
            flex-direction: column;
            align-items: flex-start;
        }

    }

    .suggestion-action {
    margin-top: 15px;
    display: flex;
    justify-content: flex-end;
}


.apply-button {
    border: none;
    border-radius: 8px;
    padding: 10px 18px;
    background: #2563eb;
    color: white;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    transition: background 0.2s ease,
                transform 0.1s ease;
}


.apply-button:hover:not(:disabled) {
    background: #1d4ed8;
    transform: translateY(-1px);
}


.apply-button:active:not(:disabled) {
    transform: translateY(0);
}


.apply-button:disabled {
    opacity: 0.6;
    cursor: not-allowed;
}


.suggestion-content {
    flex: 1;
}

.analysis-section {
    display: flex;
    align-items: center;
    gap: 20px;
    background: #eff6ff;
    border: 1px solid #bfdbfe;
    border-radius: 14px;
    padding: 25px;
    margin: 30px 0;
}

.analysis-icon {
    font-size: 45px;
}

.analysis-content {
    flex: 1;
}

.analysis-content h2 {
    margin: 0 0 7px;
    font-size: 22px;
}

.analysis-content p {
    margin: 0;
    color: #475569;
    line-height: 1.5;
}

.analysis-button {
    display: inline-block;
    padding: 13px 22px;
    background: #2563eb;
    color: white;
    text-decoration: none;
    border-radius: 8px;
    font-weight: 700;
    white-space: nowrap;
}

.analysis-button:hover {
    background: #1d4ed8;
}

</style>
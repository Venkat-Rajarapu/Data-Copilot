import { useEffect, useState } from "react";
import {
  Bot,
  Database,
  Sparkles,
  RefreshCw,
  AlertCircle,
} from "lucide-react";

import { getDatasets } from "../../../api/datasetApi";
import { askAnalyticsQuestion } from "../../../api/analyticsApi";

import ChatWindow from "../components/ChatWindow";
import QueryInput from "../components/QueryInput";

function AiAnalystPage() {
  const [datasets, setDatasets] = useState([]);
  const [selectedDatasetId, setSelectedDatasetId] = useState("");

  const [messages, setMessages] = useState([]);

  const [loadingDatasets, setLoadingDatasets] = useState(true);
  const [loading, setLoading] = useState(false);
  const [useAI, setUseAI] = useState(true);

  const [error, setError] = useState("");

  // ==========================================
  // LOAD DATASETS
  // ==========================================

  const loadDatasets = async () => {
    try {
      setLoadingDatasets(true);
      setError("");

      const response = await getDatasets();

      const datasetList = Array.isArray(response)
        ? response
        : response?.items || response?.datasets || [];

      setDatasets(datasetList);

      if (datasetList.length > 0) {
        setSelectedDatasetId((currentId) => {
          const exists = datasetList.some(
            (dataset) => String(dataset.id) === String(currentId)
          );

          return exists
            ? currentId
            : String(datasetList[0].id);
        });
      } else {
        setSelectedDatasetId("");
      }
    } catch (err) {
      console.error("Dataset loading error:", err);

      setError(
        err.response?.data?.detail ||
          "Unable to load datasets. Please check your backend connection."
      );
    } finally {
      setLoadingDatasets(false);
    }
  };

  useEffect(() => {
    loadDatasets();
  }, []);

  // ==========================================
  // ASK ANALYTICS QUESTION
  // ==========================================

  const handleAskQuestion = async (question) => {
    if (!selectedDatasetId || loading) {
      return;
    }

    setError("");

    const userMessage = {
      id: `${Date.now()}-user`,
      role: "user",
      content: question,
    };

    setMessages((previous) => [...previous, userMessage]);

    setLoading(true);

    try {
      const response = await askAnalyticsQuestion({
        datasetId: selectedDatasetId,
        question,
        useAI,
      });

      const assistantMessage = {
        id: `${Date.now()}-assistant`,
        role: "assistant",
        content: response.message,
        intent: response.intent,
        result: response.success ? response.result : undefined,
        metadata: response.metadata,
        type: response.success ? "success" : "error",
      };

      setMessages((previous) => [
        ...previous,
        assistantMessage,
      ]);
    } catch (err) {
      console.error("Analytics request error:", err);

      const errorMessage =
        err.response?.data?.detail ||
        "Unable to process your question. Please try again.";

      setMessages((previous) => [
        ...previous,
        {
          id: `${Date.now()}-error`,
          role: "assistant",
          type: "error",
          content: errorMessage,
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  // ==========================================
  // CLEAR CONVERSATION
  // ==========================================

  const clearConversation = () => {
    setMessages([]);
    setError("");
  };

  const selectedDataset = datasets.find(
    (dataset) => String(dataset.id) === String(selectedDatasetId)
  );

  // ==========================================
  // PAGE UI
  // ==========================================

  return (
    <div className="space-y-6">

      {/* PAGE HEADER */}

      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">

        <div>
          <div className="flex items-center gap-3">

            <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-cyan-500/10 text-cyan-500">
              <Bot size={26} />
            </div>

            <div>
              <h1 className="text-2xl font-bold text-[var(--color-text)]">
                AI Business Analyst
              </h1>

              <p className="mt-1 text-sm text-[var(--color-muted)]">
                Explore your datasets using natural language.
              </p>
            </div>

          </div>
        </div>

        <button
          type="button"
          onClick={clearConversation}
          disabled={messages.length === 0 || loading}
          className="rounded-xl border border-[var(--color-border)] px-4 py-2 text-sm font-medium text-[var(--color-text-secondary)] transition hover:bg-cyan-500/5 disabled:cursor-not-allowed disabled:opacity-40"
        >
          Clear Conversation
        </button>

      </div>

      {/* DATASET SELECTION */}

      <div className="rounded-2xl border border-[var(--color-border)] bg-[var(--color-card)] p-5">

        <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">

          <div className="flex items-center gap-3">

            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-blue-500/10 text-blue-500">
              <Database size={21} />
            </div>

            <div>
              <h2 className="text-sm font-bold text-[var(--color-text)]">
                Select Dataset
              </h2>

              <p className="text-xs text-[var(--color-muted)]">
                Choose the dataset you want to analyze.
              </p>
            </div>

          </div>

          <div className="flex flex-col gap-3 sm:flex-row sm:items-center">

            <select
              value={selectedDatasetId}
              onChange={(event) => {
                setSelectedDatasetId(event.target.value);
                setMessages([]);
                setError("");
              }}
              disabled={loadingDatasets || datasets.length === 0 || loading}
              className="min-w-0 rounded-xl border border-[var(--color-border)] bg-[var(--color-background)] px-4 py-3 text-sm text-[var(--color-text)] outline-none focus:border-cyan-500 sm:min-w-[240px]"
            >
              {loadingDatasets ? (
                <option value="">Loading datasets...</option>
              ) : datasets.length === 0 ? (
                <option value="">No datasets available</option>
              ) : (
                datasets.map((dataset) => (
                  <option key={dataset.id} value={dataset.id}>
                    {dataset.name}
                  </option>
                ))
              )}
            </select>

            <button
              type="button"
              onClick={loadDatasets}
              disabled={loadingDatasets || loading}
              title="Refresh datasets"
              className="flex items-center justify-center gap-2 rounded-xl border border-[var(--color-border)] px-4 py-3 text-sm text-[var(--color-text-secondary)] transition hover:bg-cyan-500/5 disabled:opacity-40"
            >
              <RefreshCw
                size={16}
                className={loadingDatasets ? "animate-spin" : ""}
              />
              Refresh
            </button>

          </div>

        </div>

        {selectedDataset && (
          <div className="mt-4 flex flex-wrap gap-3 border-t border-[var(--color-border)] pt-4">

            <span className="text-xs text-[var(--color-muted)]">
              Rows: <strong className="text-[var(--color-text)]">
                {selectedDataset.row_count ?? "—"}
              </strong>
            </span>

            <span className="text-xs text-[var(--color-muted)]">
              Columns: <strong className="text-[var(--color-text)]">
                {selectedDataset.column_count ?? "—"}
              </strong>
            </span>

          </div>
        )}

      </div>

      {/* AI MODE */}

      <div className="flex flex-col justify-between gap-3 rounded-2xl border border-[var(--color-border)] bg-[var(--color-card)] p-4 sm:flex-row sm:items-center">

        <div className="flex items-center gap-3">

          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-purple-500/10 text-purple-500">
            <Sparkles size={19} />
          </div>

          <div>
            <p className="text-sm font-semibold text-[var(--color-text)]">
              Query Interpretation Mode
            </p>

            <p className="text-xs text-[var(--color-muted)]">
              {useAI
                ? "Gemini AI interprets your questions."
                : "Rule-based query processing is enabled."}
            </p>
          </div>

        </div>

        <label className="flex cursor-pointer items-center gap-3">

          <span className="text-xs font-medium text-[var(--color-text-secondary)]">
            {useAI ? "AI Enabled" : "Rule-Based"}
          </span>

          <input
            type="checkbox"
            checked={useAI}
            onChange={(event) => setUseAI(event.target.checked)}
            disabled={loading}
            className="h-5 w-5 accent-cyan-500"
          />

        </label>

      </div>

      {/* ERROR MESSAGE */}

      {error && (
        <div className="flex items-start gap-3 rounded-xl border border-red-500/20 bg-red-500/5 p-4 text-sm text-red-500">

          <AlertCircle size={19} className="mt-0.5 shrink-0" />

          <p>{error}</p>

        </div>
      )}

      {/* CHAT WINDOW */}

      <div className="flex min-h-[550px] flex-col gap-4 rounded-2xl border border-[var(--color-border)] bg-[var(--color-card)] p-4">

        <ChatWindow
          messages={messages}
          loading={loading}
        />

        <QueryInput
          onSubmit={handleAskQuestion}
          loading={loading}
          disabled={!selectedDatasetId || loadingDatasets}
        />

        <p className="text-center text-[10px] text-[var(--color-muted)]">
          AI interprets your question. Pandas executes calculations using your actual dataset.
        </p>

      </div>

    </div>
  );
}

export default AiAnalystPage;
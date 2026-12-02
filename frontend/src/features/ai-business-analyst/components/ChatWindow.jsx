import { useEffect, useRef } from "react";
import { Bot, Sparkles } from "lucide-react";

import MessageBubble from "./MessageBubble";
import ResultTable from "./ResultTable";

function ChatWindow({ messages = [], loading = false }) {
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [messages, loading]);

  return (
    <div className="flex min-h-[400px] flex-1 flex-col overflow-y-auto rounded-2xl border border-[var(--color-border)] bg-[var(--color-background)] p-4">

      {/* EMPTY CHAT STATE */}

      {messages.length === 0 && (
        <div className="flex flex-1 flex-col items-center justify-center px-4 py-12 text-center">

          <div className="mb-5 flex h-16 w-16 items-center justify-center rounded-2xl bg-cyan-500/10 text-cyan-500">
            <Bot size={34} />
          </div>

          <h3 className="text-lg font-bold text-[var(--color-text)]">
            AI Business Analyst
          </h3>

          <p className="mt-2 max-w-md text-sm leading-6 text-[var(--color-muted)]">
            Ask questions about your uploaded dataset.
            Get instant calculations, summaries and
            insights using your actual data.
          </p>

          <div className="mt-6 grid w-full max-w-lg gap-3 sm:grid-cols-2">

            {[
              "What is the average salary?",
              "Show missing values in each column",
              "Show total sales by city",
              "Show the top 5 customers by sales",
            ].map((suggestion) => (
              <div
                key={suggestion}
                className="flex items-center gap-2 rounded-xl border border-[var(--color-border)] bg-[var(--color-card)] p-3 text-left text-xs text-[var(--color-text-secondary)]"
              >
                <Sparkles
                  size={14}
                  className="shrink-0 text-cyan-500"
                />

                {suggestion}
              </div>
            ))}

          </div>
        </div>
      )}

      {/* CONVERSATION MESSAGES */}

      <div className="space-y-6">

        {messages.map((message, index) => (
          <div
            key={message.id || index}
            className="space-y-3"
          >

            <MessageBubble message={message} />

            {/* ANALYTICS RESULT */}

            {message.result !== undefined &&
              message.result !== null && (
                <div className="ml-12 max-w-[90%]">

                  <div className="mb-2 flex flex-wrap items-center gap-2">

                    {message.intent && (
                      <span className="rounded-full bg-cyan-500/10 px-3 py-1 text-[10px] font-semibold capitalize text-cyan-500">
                        {message.intent.replaceAll("_", " ")}
                      </span>
                    )}

                    {message.metadata && (
                      <span className="text-[10px] text-[var(--color-muted)]">
                        {message.metadata.total_rows} rows ·{" "}
                        {message.metadata.total_columns} columns
                      </span>
                    )}

                  </div>

                  <ResultTable result={message.result} />

                </div>
              )}

          </div>
        ))}

      </div>

      {/* LOADING INDICATOR */}

      {loading && (
        <div className="mt-6 flex items-center gap-3">

          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-cyan-500/10 text-cyan-500">
            <Bot size={19} />
          </div>

          <div className="rounded-xl border border-[var(--color-border)] bg-[var(--color-card)] px-4 py-3">

            <p className="animate-pulse text-sm text-[var(--color-muted)]">
              Analyzing your dataset...
            </p>

          </div>

        </div>
      )}

      <div ref={bottomRef} />

    </div>
  );
}

export default ChatWindow;
import { useState } from "react";
import { Send, Loader2 } from "lucide-react";

function QueryInput({ onSubmit, loading, disabled = false }) {
  const [question, setQuestion] = useState("");

  const handleSubmit = (event) => {
    event.preventDefault();

    const trimmedQuestion = question.trim();

    if (!trimmedQuestion || loading || disabled) {
      return;
    }

    onSubmit(trimmedQuestion);
    setQuestion("");
  };

  return (
    <form
      onSubmit={handleSubmit}
      className="flex items-end gap-3 rounded-2xl border border-[var(--color-border)] bg-[var(--color-card)] p-3 shadow-sm"
    >
      <textarea
        value={question}
        onChange={(event) => setQuestion(event.target.value)}
        onKeyDown={(event) => {
          if (event.key === "Enter" && !event.shiftKey) {
            event.preventDefault();
            handleSubmit(event);
          }
        }}
        placeholder="Ask something about your dataset..."
        rows={2}
        disabled={loading || disabled}
        maxLength={1000}
        className="max-h-32 min-h-[52px] flex-1 resize-none bg-transparent px-2 py-2 text-sm text-[var(--color-text)] outline-none placeholder:text-[var(--color-muted)] disabled:cursor-not-allowed"
      />

      <button
        type="submit"
        disabled={!question.trim() || loading || disabled}
        className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-cyan-600 text-white transition hover:bg-cyan-700 disabled:cursor-not-allowed disabled:opacity-40"
        title="Send question"
      >
        {loading ? (
          <Loader2 size={19} className="animate-spin" />
        ) : (
          <Send size={19} />
        )}
      </button>
    </form>
  );
}

export default QueryInput;
import { Bot, User, AlertCircle, CheckCircle2 } from "lucide-react";

function MessageBubble({ message }) {
  const isUser = message?.role === "user";
  const isError = message?.type === "error";

  return (
    <div
      className={`flex w-full gap-3 ${
        isUser ? "justify-end" : "justify-start"
      }`}
    >
      {!isUser && (
        <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-cyan-500/10 text-cyan-500">
          <Bot size={19} />
        </div>
      )}

      <div
        className={`max-w-[85%] rounded-2xl px-4 py-3 ${
          isUser
            ? "rounded-br-sm bg-cyan-600 text-white"
            : isError
            ? "rounded-bl-sm border border-red-500/20 bg-red-500/5"
            : "rounded-bl-sm border border-[var(--color-border)] bg-[var(--color-card)]"
        }`}
      >
        <div className="mb-1 flex items-center gap-2">
          {isUser ? (
            <User size={13} />
          ) : isError ? (
            <AlertCircle size={14} className="text-red-500" />
          ) : (
            <CheckCircle2 size={14} className="text-emerald-500" />
          )}

          <span
            className={`text-xs font-semibold ${
              isUser
                ? "text-white/90"
                : isError
                ? "text-red-500"
                : "text-[var(--color-text-secondary)]"
            }`}
          >
            {isUser ? "You" : "AI Business Analyst"}
          </span>
        </div>

        <p
          className={`whitespace-pre-wrap break-words text-sm leading-6 ${
            isUser
              ? "text-white"
              : isError
              ? "text-red-500"
              : "text-[var(--color-text)]"
          }`}
        >
          {message?.content || ""}
        </p>
      </div>

      {isUser && (
        <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-blue-500/10 text-blue-500">
          <User size={19} />
        </div>
      )}
    </div>
  );
}

export default MessageBubble;
function ValueDisplay({ value, depth = 0 }) {
  if (value === null || value === undefined) {
    return <span>—</span>;
  }

  if (typeof value === "boolean") {
    return <span>{value ? "Yes" : "No"}</span>;
  }

  if (typeof value !== "object") {
    return <span>{String(value)}</span>;
  }

  // Prevent excessively deep nested rendering
  if (depth >= 3) {
    return (
      <pre className="whitespace-pre-wrap break-words text-xs">
        {JSON.stringify(value, null, 2)}
      </pre>
    );
  }

  // Render arrays
  if (Array.isArray(value)) {
    if (value.length === 0) {
      return <span>No records</span>;
    }

    // Array of objects
    if (
      value.every(
        (item) =>
          item &&
          typeof item === "object" &&
          !Array.isArray(item)
      )
    ) {
      const columns = [
        ...new Set(value.flatMap((item) => Object.keys(item))),
      ];

      return (
        <div className="overflow-x-auto">
          <table className="w-full border-collapse text-left text-xs">
            <thead>
              <tr className="bg-cyan-500/10">
                {columns.map((column) => (
                  <th
                    key={column}
                    className="border-b border-[var(--color-border)] px-3 py-2"
                  >
                    {column.replaceAll("_", " ")}
                  </th>
                ))}
              </tr>
            </thead>

            <tbody>
              {value.map((item, index) => (
                <tr
                  key={index}
                  className="border-b border-[var(--color-border)] last:border-0"
                >
                  {columns.map((column) => (
                    <td key={column} className="px-3 py-2">
                      <ValueDisplay
                        value={item[column]}
                        depth={depth + 1}
                      />
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      );
    }

    // Array of primitive values
    // Display values with commas, e.g. 28, 30
    return (
      <span className="break-words">
        {value.map((item, index) => (
          <span key={index}>
            {index > 0 && ", "}
            <ValueDisplay
              value={item}
              depth={depth + 1}
            />
          </span>
        ))}
      </span>
    );
  }

  // Render nested objects
  return (
    <div className="grid gap-2 sm:grid-cols-2">
      {Object.entries(value).map(([key, item]) => (
        <div
          key={key}
          className="rounded-lg bg-[var(--color-bg)] p-2"
        >
          <p className="mb-1 text-xs capitalize text-[var(--color-muted)]">
            {key.replaceAll("_", " ")}
          </p>

          <div className="break-words text-sm font-medium">
            <ValueDisplay value={item} depth={depth + 1} />
          </div>
        </div>
      ))}
    </div>
  );
}

function ResultTable({ result }) {
  if (result === null || result === undefined) {
    return (
      <p className="text-sm text-[var(--color-muted)]">
        No result available.
      </p>
    );
  }

  // Array results
  if (Array.isArray(result)) {
    if (result.length === 0) {
      return (
        <p className="text-sm text-[var(--color-muted)]">
          No records found.
        </p>
      );
    }

    // Array of objects
    if (
      result.every(
        (row) =>
          row &&
          typeof row === "object" &&
          !Array.isArray(row)
      )
    ) {
      const columns = [
        ...new Set(result.flatMap((row) => Object.keys(row))),
      ];

      return (
        <div className="mt-3 w-full overflow-x-auto rounded-xl border border-[var(--color-border)]">
          <table className="w-full border-collapse text-left text-sm">
            <thead>
              <tr className="bg-cyan-500/10">
                {columns.map((column) => (
                  <th
                    key={column}
                    className="whitespace-nowrap border-b border-[var(--color-border)] px-4 py-3 font-semibold"
                  >
                    {column.replaceAll("_", " ")}
                  </th>
                ))}
              </tr>
            </thead>

            <tbody>
              {result.map((row, rowIndex) => (
                <tr
                  key={rowIndex}
                  className="border-b border-[var(--color-border)] last:border-0"
                >
                  {columns.map((column) => (
                    <td
                      key={column}
                      className="px-4 py-3 text-[var(--color-text-secondary)]"
                    >
                      <ValueDisplay value={row[column]} />
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      );
    }

    return (
      <div className="mt-3">
        <ValueDisplay value={result} />
      </div>
    );
  }

  // Object results
  if (typeof result === "object") {
    return (
      <div className="mt-3 grid gap-3 sm:grid-cols-2">
        {Object.entries(result).map(([key, value]) => (
          <div
            key={key}
            className="rounded-xl border border-[var(--color-border)] bg-[var(--color-card)] p-3"
          >
            <p className="mb-2 text-xs capitalize text-[var(--color-muted)]">
              {key.replaceAll("_", " ")}
            </p>

            <div className="break-words text-sm font-semibold text-[var(--color-text)]">
              <ValueDisplay value={value} />
            </div>
          </div>
        ))}
      </div>
    );
  }

  // Numeric and string results
  return (
    <div className="mt-3 rounded-xl border border-cyan-500/20 bg-cyan-500/5 p-4">
      <p className="text-xs text-[var(--color-muted)]">
        Analytics Result
      </p>

      <p className="mt-1 break-words text-2xl font-bold text-cyan-500">
        {String(result)}
      </p>
    </div>
  );
}

export default ResultTable;
export default function DateRangePicker({
  startDate,
  endDate,
  currentLabel,
  onStartDateChange,
  onEndDateChange,
}) {
  const isCurrent = !endDate;
  const isCheckboxDisabled = !startDate;

  return (
    <div className="space-y-2.5">
      <div className="grid grid-cols-2 gap-3">
        <label className="block">
          <span className="field-label">Start date</span>
          <input
            type="month"
            value={startDate || ""}
            onChange={(e) => onStartDateChange(e.target.value)}
            className="field"
          />
        </label>

        <label className="block">
          <span className="field-label">End date</span>
          <input
            type="month"
            disabled={isCurrent}
            value={endDate || ""}
            onChange={(e) => onEndDateChange(e.target.value)}
            className="field"
          />
        </label>
      </div>

      <label className="flex items-center gap-2 text-xs text-muted-foreground">
        <input
          type="checkbox"
          className="h-3.5 w-3.5 accent-primary"
          checked={isCurrent}
          onChange={(e) => onEndDateChange(e.target.checked ? "" : startDate)}
        />
        {currentLabel}
      </label>

      {isCheckboxDisabled && (
        <p className="text-[11px] text-amber-600 dark:text-amber-400">
          Please select a start date first.
        </p>
      )}
    </div>
  );
}

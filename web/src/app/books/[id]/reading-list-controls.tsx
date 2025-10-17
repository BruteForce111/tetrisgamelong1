"use client";

import { useState, useEffect } from "react";

type Status = "PLANNED" | "CURRENTLY_READING" | "COMPLETED" | null;

export default function ReadingListControls({ bookId }: { bookId: string }) {
  const [status, setStatus] = useState<Status>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    let active = true;
    (async () => {
      const res = await fetch(`/api/reading-list?bookId=${bookId}`);
      if (!active) return;
      if (res.ok) {
        const data = (await res.json()) as { status: Status };
        setStatus(data.status ?? null);
      }
    })();
    return () => {
      active = false;
    };
  }, [bookId]);

  async function update(newStatus: Exclude<Status, null>) {
    setLoading(true);
    const res = await fetch(`/api/reading-list`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ bookId, status: newStatus }),
    });
    setLoading(false);
    if (res.ok) setStatus(newStatus);
  }

  return (
    <div className="flex items-center gap-2">
      <span className="text-sm text-gray-600">Status:</span>
      <select
        className="border rounded px-2 py-1"
        value={status ?? ""}
        onChange={(e) => update(e.target.value as Exclude<Status, null>)}
        disabled={loading}
      >
        <option value="">Not in list</option>
        <option value="PLANNED">Planned</option>
        <option value="CURRENTLY_READING">Currently Reading</option>
        <option value="COMPLETED">Completed</option>
      </select>
    </div>
  );
}

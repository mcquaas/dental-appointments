"use client";

import { useState, useEffect, Suspense } from "react";
import { useRouter, useSearchParams } from "next/navigation";

const API = "/api";

function BookingContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const rawPatientId = searchParams.get("patient_id");
  const patientId = rawPatientId && !Number.isNaN(parseInt(rawPatientId, 10)) ? rawPatientId : null;
  const triageId = searchParams.get("triage_id");
  const [slots, setSlots] = useState<{ date: string; time: string }[]>([]);
  const [loading, setLoading] = useState(true);
  const [selected, setSelected] = useState<{ date: string; time: string } | null>(null);
  const [confirming, setConfirming] = useState(false);

  useEffect(() => {
    const from = new Date();
    from.setDate(from.getDate() + 1);
    const to = new Date(from);
    to.setDate(to.getDate() + 6);
    fetch(
      `${API}/appointments/availability?from_date=${from.toISOString().slice(0, 10)}&to_date=${to.toISOString().slice(0, 10)}`
    )
      .then((r) => r.json())
      .then((d) => setSlots(d.slots || []))
      .finally(() => setLoading(false));
  }, []);

  async function confirmBooking() {
    if (!selected || !patientId) return;
    setConfirming(true);
    try {
      const res = await fetch(`${API}/appointments/create`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          patient_id: parseInt(patientId, 10),
          triage_id: triageId ? parseInt(triageId, 10) : null,
          date: selected.date,
          time: selected.time,
        }),
      });
      const apt = await res.json();
      router.push(`/confirmation?id=${apt.id}&date=${selected.date}&time=${selected.time}`);
    } finally {
      setConfirming(false);
    }
  }

  if (!patientId) {
    return (
      <main className="mx-auto max-w-2xl px-4 py-8">
        <p className="text-slate-600">Missing patient. Start from <a href="/chat" className="text-dental-teal underline">triage</a>.</p>
      </main>
    );
  }

  const byDate = slots.reduce<Record<string, string[]>>((acc, s) => {
    if (!acc[s.date]) acc[s.date] = [];
    acc[s.date].push(s.time);
    return acc;
  }, {});
  const dates = Object.keys(byDate).sort();

  return (
    <main className="mx-auto max-w-2xl px-4 py-8">
      <h1 className="mb-6 text-2xl font-semibold text-dental-teal">Choose a time</h1>
      {loading ? (
        <p className="text-slate-500">Loading availability...</p>
      ) : (
        <div className="space-y-6">
          {dates.map((date) => (
            <div key={date}>
              <p className="mb-2 font-medium text-dental-slate">{date}</p>
              <div className="flex flex-wrap gap-2">
                {(byDate[date] || []).map((time) => {
                  const isSelected = selected?.date === date && selected?.time === time;
                  return (
                    <button
                      key={time}
                      onClick={() => setSelected({ date, time })}
                      className={`rounded-lg px-4 py-2 text-sm ${
                        isSelected
                          ? "bg-dental-teal text-white"
                          : "border border-slate-200 hover:bg-dental-mint/30"
                      }`}
                    >
                      {time}
                    </button>
                  );
                })}
              </div>
            </div>
          ))}
          {selected && (
            <div className="border-t border-slate-200 pt-4">
              <p className="mb-2 text-sm text-slate-600">
                Selected: {selected.date} at {selected.time}
              </p>
              <button
                onClick={confirmBooking}
                disabled={confirming}
                className="rounded-lg bg-dental-teal px-6 py-2 text-white hover:bg-dental-teal/90 disabled:opacity-50"
              >
                {confirming ? "Booking..." : "Confirm appointment"}
              </button>
            </div>
          )}
        </div>
      )}
    </main>
  );
}

export default function BookingPage() {
  return (
    <Suspense fallback={<p className="p-8 text-center text-slate-500">Loading...</p>}>
      <BookingContent />
    </Suspense>
  );
}

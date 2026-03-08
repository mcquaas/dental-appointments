"use client";

import { useState, useRef, useEffect, Suspense } from "react";
import { useRouter, useSearchParams } from "next/navigation";

const API = "/api";

type Message = { role: "bot" | "user"; text: string };

function getSessionIdFromUrl(): string | null {
  if (typeof window === "undefined") return null;
  const params = new URLSearchParams(window.location.search);
  return params.get("session_id");
}

function ChatContent() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [sessionId, setSessionId] = useState<number | null>(null);
  const [options, setOptions] = useState<string[] | null>(null);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [triageDone, setTriageDone] = useState(false);
  const [patientForm, setPatientForm] = useState({ name: "", phone: "", email: "", age: "" });
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [mounted, setMounted] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);
  const router = useRouter();
  const searchParams = useSearchParams();
  const paramSessionId = searchParams.get("session_id");
  const urlSessionId = paramSessionId ?? (typeof window !== "undefined" ? getSessionIdFromUrl() : null);

  useEffect(() => {
    setMounted(true);
  }, []);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  useEffect(() => {
    if (!mounted) return;
    if (urlSessionId) {
      const id = parseInt(urlSessionId, 10);
      if (!isNaN(id)) {
        setSessionId(id);
        setTriageDone(true);
        setMessages([{ role: "bot", text: "Triage completed via WhatsApp. Please enter your details to book." }]);
        return;
      }
    }
    if (!urlSessionId && sessionId === null && messages.length === 0) {
      startTriage();
    }
  }, [mounted, urlSessionId]);

  async function startTriage() {
    setLoading(true);
    try {
      const res = await fetch(`${API}/triage/start`, { method: "POST" });
      const data = await res.json();
      setSessionId(data.session_id);
      setMessages([{ role: "bot", text: data.message }]);
      setOptions(data.options || null);
    } finally {
      setLoading(false);
    }
  }

  async function sendAnswer(answer: string) {
    if (!sessionId || loading) return;
    setMessages((m) => [...m, { role: "user", text: answer }]);
    setOptions(null);
    setInput("");
    setLoading(true);
    try {
      const res = await fetch(`${API}/triage/answer`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ session_id: sessionId, answer }),
      });
      const data = await res.json();
      setMessages((m) => [...m, { role: "bot", text: data.message }]);
      setOptions(data.options || null);
      if (data.done) setTriageDone(true);
    } finally {
      setLoading(false);
    }
  }

  async function submitPatient(e: React.FormEvent) {
    e.preventDefault();
    if (!patientForm.name || !patientForm.phone || !patientForm.email) return;
    setSubmitError(null);
    setLoading(true);
    try {
      const res = await fetch(`${API}/patients/create`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          name: patientForm.name,
          phone: patientForm.phone,
          email: patientForm.email,
          age: patientForm.age ? parseInt(patientForm.age, 10) : null,
          triage_session_id: sessionId,
        }),
      });
      const data = await res.json();
      if (!res.ok) {
        const msg = data?.detail ? (Array.isArray(data.detail) ? data.detail.map((x: { msg?: string }) => x.msg).join(", ") : String(data.detail)) : "Could not save. Try again.";
        setSubmitError(msg);
        return;
      }
      if (data?.id != null) {
        router.push(`/booking?patient_id=${data.id}&triage_id=${sessionId ?? ""}`);
      } else {
        setSubmitError("Invalid response. Try again.");
      }
    } catch (err) {
      setSubmitError("Network error. Check connection and try again.");
    } finally {
      setLoading(false);
    }
  }

  if (sessionId === null && messages.length === 0) {
    return (
      <main className="mx-auto flex min-h-screen max-w-2xl flex-col justify-center px-4">
        <p className="text-center text-slate-500">Starting triage...</p>
      </main>
    );
  }

  return (
    <main className="mx-auto flex min-h-screen max-w-2xl flex-col px-4 py-8">
      <h1 className="mb-6 text-2xl font-semibold text-dental-teal">Dental Triage</h1>
      <div className="flex flex-1 flex-col gap-4 overflow-y-auto rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
        {messages.map((msg, i) => (
          <div
            key={i}
            className={`max-w-[85%] rounded-2xl px-4 py-2 ${
              msg.role === "bot"
                ? "self-start bg-dental-mint/50 text-dental-slate"
                : "self-end bg-dental-teal text-white"
            }`}
          >
            {msg.text}
          </div>
        ))}
        {triageDone && (
          <form onSubmit={submitPatient} className="flex flex-col gap-3 rounded-xl bg-slate-50 p-4">
            <input
              placeholder="Name"
              value={patientForm.name}
              onChange={(e) => setPatientForm((f) => ({ ...f, name: e.target.value }))}
              className="rounded-lg border border-slate-200 px-3 py-2"
              required
            />
            <input
              placeholder="Phone"
              value={patientForm.phone}
              onChange={(e) => setPatientForm((f) => ({ ...f, phone: e.target.value }))}
              className="rounded-lg border border-slate-200 px-3 py-2"
              required
            />
            <input
              type="email"
              placeholder="Email"
              value={patientForm.email}
              onChange={(e) => setPatientForm((f) => ({ ...f, email: e.target.value }))}
              className="rounded-lg border border-slate-200 px-3 py-2"
              required
            />
            <input
              type="number"
              placeholder="Age (optional)"
              value={patientForm.age}
              onChange={(e) => setPatientForm((f) => ({ ...f, age: e.target.value }))}
              className="rounded-lg border border-slate-200 px-3 py-2"
            />
            {submitError && (
              <p className="text-sm text-red-600" role="alert">{submitError}</p>
            )}
            <button
              type="submit"
              disabled={loading}
              className="rounded-lg bg-dental-teal py-2 text-white hover:bg-dental-teal/90 disabled:opacity-50"
            >
              {loading ? "Saving..." : "Continue to booking"}
            </button>
          </form>
        )}
        {!triageDone && options && (
          <div className="flex flex-wrap gap-2">
            {options.map((opt, i) => (
              <button
                key={i}
                onClick={() => sendAnswer(opt)}
                className="rounded-full border border-dental-teal bg-white px-4 py-2 text-sm text-dental-teal hover:bg-dental-mint/30"
              >
                {opt}
              </button>
            ))}
          </div>
        )}
        {!triageDone && !options && !loading && (
          <form
            onSubmit={(e) => {
              e.preventDefault();
              if (input.trim()) sendAnswer(input.trim());
            }}
            className="flex gap-2"
          >
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Type your answer..."
              className="flex-1 rounded-lg border border-slate-200 px-3 py-2"
            />
            <button
              type="submit"
              className="rounded-lg bg-dental-teal px-4 py-2 text-white hover:bg-dental-teal/90"
            >
              Send
            </button>
          </form>
        )}
        {loading && <p className="text-sm text-slate-500">...</p>}
        <div ref={bottomRef} />
      </div>
    </main>
  );
}

export default function ChatPage() {
  return (
    <Suspense fallback={<main className="flex min-h-screen items-center justify-center"><p>Loading...</p></main>}>
      <ChatContent />
    </Suspense>
  );
}

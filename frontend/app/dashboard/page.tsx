"use client";

import { useState, useEffect } from "react";

const API = "/api";

type Appointment = { id: number; patient_id: number; date: string; time: string; status: string };

export default function DashboardPage() {
  const [token, setToken] = useState<string | null>(null);
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [appointments, setAppointments] = useState<Appointment[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    const t = typeof window !== "undefined" ? localStorage.getItem("dentist_token") : null;
    setToken(t);
    if (t) fetchAppointments(t);
  }, []);

  async function login(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    try {
      const res = await fetch(`${API}/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username, password }),
      });
      if (!res.ok) {
        alert("Invalid credentials. Try dentist / dentist123");
        return;
      }
      const data = await res.json();
      localStorage.setItem("dentist_token", data.access_token);
      setToken(data.access_token);
      fetchAppointments(data.access_token);
    } finally {
      setLoading(false);
    }
  }

  async function fetchAppointments(t: string) {
    const from = new Date().toISOString().slice(0, 10);
    const res = await fetch(`${API}/appointments/?from_date=${from}`);
    const data = await res.json();
    setAppointments(Array.isArray(data) ? data : []);
  }

  if (token === null) {
    return (
      <main className="mx-auto flex min-h-screen max-w-md flex-col justify-center px-4">
        <form onSubmit={login} className="rounded-xl border border-slate-200 bg-white p-6 shadow">
          <h1 className="mb-4 text-xl font-semibold text-dental-teal">Dentist dashboard</h1>
          <input
            placeholder="Username"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            className="mb-3 w-full rounded-lg border border-slate-200 px-3 py-2"
          />
          <input
            type="password"
            placeholder="Password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="mb-4 w-full rounded-lg border border-slate-200 px-3 py-2"
          />
          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-lg bg-dental-teal py-2 text-white hover:bg-dental-teal/90 disabled:opacity-50"
          >
            Log in
          </button>
          <p className="mt-3 text-center text-xs text-slate-500">Demo: dentist / dentist123</p>
        </form>
      </main>
    );
  }

  return (
    <main className="mx-auto max-w-4xl px-4 py-8">
      <div className="mb-6 flex items-center justify-between">
        <h1 className="text-2xl font-semibold text-dental-teal">Dashboard</h1>
        <button
          onClick={() => {
            localStorage.removeItem("dentist_token");
            setToken(null);
          }}
          className="text-sm text-slate-500 hover:text-slate-700"
        >
          Log out
        </button>
      </div>
      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="mb-4 font-medium text-dental-slate">Upcoming appointments</h2>
        {appointments.length === 0 ? (
          <p className="text-slate-500">No upcoming appointments.</p>
        ) : (
          <ul className="space-y-2">
            {appointments.map((apt) => (
              <li
                key={apt.id}
                className="flex items-center justify-between rounded-lg border border-slate-100 py-2 px-3"
              >
                <span>
                  #{apt.id} — {apt.date} at {apt.time} (patient_id: {apt.patient_id})
                </span>
                <span className="text-sm text-slate-500">{apt.status}</span>
              </li>
            ))}
          </ul>
        )}
      </section>
    </main>
  );
}

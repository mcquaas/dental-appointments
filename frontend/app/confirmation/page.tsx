"use client";

import { useSearchParams } from "next/navigation";
import Link from "next/link";
import { Suspense } from "react";

function ConfirmationContent() {
  const searchParams = useSearchParams();
  const id = searchParams.get("id");
  const date = searchParams.get("date");
  const time = searchParams.get("time");

  return (
    <main className="mx-auto flex min-h-screen max-w-lg flex-col items-center justify-center px-4">
      <div className="w-full rounded-2xl border border-dental-mint bg-white p-8 shadow-lg">
        <h1 className="mb-4 text-2xl font-semibold text-dental-teal">Appointment confirmed</h1>
        <p className="mb-2 text-slate-600">Your appointment is confirmed.</p>
        {date && <p className="font-medium">Date: {date}</p>}
        {time && <p className="font-medium">Time: {time}</p>}
        <p className="mt-2 text-sm text-slate-500">Location: Dental Clinic</p>
        {id && <p className="mt-1 text-xs text-slate-400">Ref: #{id}</p>}
        <p className="mt-6 text-sm text-slate-600">
          We will send you a reminder 24h and 3h before your appointment.
        </p>
        <Link
          href="/"
          className="mt-8 inline-block rounded-lg bg-dental-teal px-6 py-2 text-white hover:bg-dental-teal/90"
        >
          Back to home
        </Link>
      </div>
    </main>
  );
}

export default function ConfirmationPage() {
  return (
    <Suspense fallback={<p className="p-8 text-center">Loading...</p>}>
      <ConfirmationContent />
    </Suspense>
  );
}

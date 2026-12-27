"use client";

import { useEffect, useState } from "react";
import { getHealth } from "@/lib/api";

type ConnectionState = "checking" | "connected" | "unavailable";

export default function Home() {
  const [connectionState, setConnectionState] = useState<ConnectionState>("checking");
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    let active = true;
    getHealth()
      .then((health) => {
        if (active) {
          setConnectionState(health.data.status === "ok" ? "connected" : "unavailable");
        }
      })
      .catch(() => {
        if (active) {
          setConnectionState("unavailable");
        }
      });

    return () => {
      active = false;
    };
  }, [attempt]);

  const statusLabel = {
    checking: "연결 상태 확인 중",
    connected: "Backend 연결됨",
    unavailable: "Backend 연결할 수 없음",
  }[connectionState];

  return (
    <main className="flex min-h-screen items-center justify-center bg-slate-50 px-6 py-16 text-slate-950">
      <section className="w-full max-w-2xl rounded-2xl border border-slate-200 bg-white p-8 shadow-sm sm:p-12">
        <p className="text-sm font-semibold tracking-wide text-indigo-700">SPEC DETECTIVE</p>
        <h1 className="mt-4 text-3xl font-bold tracking-tight sm:text-4xl">
          요구사항을 명확한 개발 명세로
        </h1>
        <p className="mt-4 max-w-xl leading-7 text-slate-600">
          모호하거나 빠진 요구사항을 찾아 현업과 개발자가 함께 검토할 수 있도록 돕습니다.
          지금은 기본 서비스 연결 상태를 확인할 수 있습니다.
        </p>

        <div className="mt-8 flex flex-wrap items-center gap-4 rounded-xl bg-slate-50 p-5">
          <span
            aria-label={statusLabel}
            className={`h-3 w-3 rounded-full ${
              connectionState === "connected"
                ? "bg-emerald-500"
                : connectionState === "unavailable"
                  ? "bg-rose-500"
                  : "animate-pulse bg-amber-400"
            }`}
          />
          <p aria-live="polite" className="font-medium">
            {statusLabel}
          </p>
          <button
            className="ml-auto rounded-lg border border-slate-300 px-4 py-2 text-sm font-semibold hover:bg-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-600"
            onClick={() => {
              setConnectionState("checking");
              setAttempt((current) => current + 1);
            }}
            type="button"
          >
            다시 확인
          </button>
        </div>
      </section>
    </main>
  );
}

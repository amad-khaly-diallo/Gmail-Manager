"use client";

export default function Erreur({ retry }: { error: unknown; retry: () => void }) {
  return (
    <main className="mx-auto max-w-3xl space-y-3 px-4 py-10">
      <h1 className="text-xl font-semibold">Impossible de lire le journal</h1>
      <p className="text-sm text-zinc-500">
        Vérifie SUPABASE_URL et SUPABASE_SERVICE_KEY dans .env.local, et que la migration a été appliquée.
        Le détail de l’erreur est dans le terminal de `npm run dev`.
      </p>
      <button onClick={() => retry()} className="rounded border px-3 py-1 text-sm">
        Réessayer
      </button>
    </main>
  );
}

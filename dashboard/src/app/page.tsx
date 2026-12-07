import { connection } from "next/server";
import { Suspense } from "react";
import { actionsDesPassages, passagesRecents, type Action, type Passage } from "@/lib/journal";

const dateFr = new Intl.DateTimeFormat("fr-FR", {
  dateStyle: "short",
  timeStyle: "short",
  timeZone: "Europe/Paris",
});

const STATUTS: Record<Passage["statut"], { texte: string; classe: string }> = {
  reussi: { texte: "Réussi", classe: "bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-300" },
  echec: { texte: "Échec", classe: "bg-red-100 text-red-800 dark:bg-red-950 dark:text-red-300" },
  en_cours: { texte: "En cours", classe: "bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-300" },
};

const OUTILS: Record<string, string> = {
  mcp__gmail__lire_mails: "Lecture",
  mcp__gmail__ajouter_libelle: "Libellé",
  mcp__gmail__creer_brouillon: "Brouillon",
};

function texte(v: unknown) {
  return typeof v === "string" ? v : "";
}

function LigneAction({ action }: { action: Action }) {
  const e = action.entree;
  const libelle = texte(e.libelle);
  const raison = texte(e.raison);
  const brouillon = texte(e.texte);
  return (
    <li className="grid grid-cols-[6rem_1fr] gap-3 py-2 text-sm">
      <span className="font-medium text-zinc-500">{OUTILS[action.outil] ?? action.outil}</span>
      <div className="min-w-0 space-y-1">
        {libelle && (
          <span className="mr-2 rounded bg-zinc-100 px-1.5 py-0.5 text-xs font-semibold dark:bg-zinc-800">
            {libelle}
          </span>
        )}
        {raison && <span>{raison}</span>}
        {brouillon && (
          <p className="whitespace-pre-wrap rounded border border-zinc-200 p-2 text-zinc-700 dark:border-zinc-800 dark:text-zinc-300">
            {brouillon}
          </p>
        )}
        {action.resultat && <p className="truncate text-xs text-zinc-500">{action.resultat}</p>}
      </div>
    </li>
  );
}

function CartePassage({ passage, actions }: { passage: Passage; actions: Action[] }) {
  const statut = STATUTS[passage.statut];
  const libelles = actions.filter((a) => a.outil === "mcp__gmail__ajouter_libelle").length;
  const brouillons = actions.filter((a) => a.outil === "mcp__gmail__creer_brouillon").length;
  return (
    <details className="rounded-lg border border-zinc-200 dark:border-zinc-800">
      <summary className="flex cursor-pointer flex-wrap items-center gap-3 p-4">
        <time dateTime={passage.debut} className="font-medium tabular-nums">
          {dateFr.format(new Date(passage.debut))}
        </time>
        <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${statut.classe}`}>{statut.texte}</span>
        <span className="text-sm text-zinc-500">
          {libelles} libellé{libelles > 1 ? "s" : ""} · {brouillons} brouillon{brouillons > 1 ? "s" : ""}
        </span>
      </summary>
      <div className="space-y-3 border-t border-zinc-200 p-4 dark:border-zinc-800">
        {passage.resume && <p className="whitespace-pre-wrap text-sm">{passage.resume}</p>}
        {actions.length > 0 ? (
          <ul className="divide-y divide-zinc-100 dark:divide-zinc-900">
            {actions.map((a) => (
              <LigneAction key={a.id} action={a} />
            ))}
          </ul>
        ) : (
          <p className="text-sm text-zinc-500">Aucune action enregistrée.</p>
        )}
      </div>
    </details>
  );
}

async function Journal() {
  await connection();
  const passages = await passagesRecents();
  if (passages.length === 0) {
    return <p className="text-zinc-500">Aucun passage pour l’instant. Lance `python lancer.py` dans le backend.</p>;
  }
  const actions = await actionsDesPassages(passages.map((p) => p.id));
  return (
    <div className="space-y-3">
      {passages.map((p) => (
        <CartePassage key={p.id} passage={p} actions={actions.filter((a) => a.passage_id === p.id)} />
      ))}
    </div>
  );
}

export default function Page() {
  return (
    <main className="mx-auto w-full max-w-3xl space-y-6 px-4 py-10">
      <header>
        <h1 className="text-2xl font-semibold">Agent mail</h1>
        <p className="text-zinc-500">Les 20 derniers passages, du plus récent au plus ancien.</p>
      </header>
      <Suspense fallback={<p className="text-zinc-500">Chargement…</p>}>
        <Journal />
      </Suspense>
    </main>
  );
}

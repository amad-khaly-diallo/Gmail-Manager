-- Un passage = une exécution de l'agent (une par heure)
create table public.passages (
  id uuid primary key default gen_random_uuid(),
  debut timestamptz not null default now(),
  fin timestamptz,
  statut text not null default 'en_cours' check (statut in ('en_cours', 'reussi', 'echec')),
  resume text
);

create index passages_debut_idx on public.passages (debut desc);

-- Chaque appel d'outil de l'agent, rempli par le hook PostToolUse
create table public.journal (
  id bigint generated always as identity primary key,
  passage_id uuid not null references public.passages (id) on delete cascade,
  outil text not null,
  entree jsonb not null,
  resultat text,
  cree_le timestamptz not null default now()
);

create index journal_passage_idx on public.journal (passage_id);
create index journal_cree_le_idx on public.journal (cree_le desc);

-- Aucune policy : seule la clé service (côté serveur) peut lire et écrire.
alter table public.passages enable row level security;
alter table public.journal enable row level security;

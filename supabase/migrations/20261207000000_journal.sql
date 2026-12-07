create table public.journal (
  id bigint generated always as identity primary key,
  passage_id uuid not null,
  outil text not null,
  entree jsonb not null,
  resultat text,
  cree_le timestamptz not null default now()
);

create index journal_cree_le_idx on public.journal (cree_le desc);

-- Aucune policy : seule la clé service (côté serveur) peut lire et écrire.
alter table public.journal enable row level security;

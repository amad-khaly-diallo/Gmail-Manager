import "server-only";
import { supabaseServer } from "./supabase";

export type Passage = {
  id: string;
  debut: string;
  fin: string | null;
  statut: "en_cours" | "reussi" | "echec";
  resume: string | null;
};

export type Action = {
  id: number;
  passage_id: string;
  outil: string;
  entree: Record<string, unknown>;
  resultat: string | null;
  cree_le: string;
};

export async function passagesRecents(limite = 20) {
  const { data, error } = await supabaseServer()
    .from("passages")
    .select("*")
    .order("debut", { ascending: false })
    .limit(limite);
  if (error) throw new Error(error.message);
  return data as Passage[];
}

export async function actionsDesPassages(ids: string[]) {
  if (ids.length === 0) return [];
  const { data, error } = await supabaseServer()
    .from("journal")
    .select("*")
    .in("passage_id", ids)
    .order("cree_le", { ascending: true });
  if (error) throw new Error(error.message);
  return data as Action[];
}

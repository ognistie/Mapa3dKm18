import { useCallback, type RefObject } from "react";
import { Jogo, type Avisos } from "./Jogo";
import { useJogo } from "./useJogo";

/** O Unreal roda neste computador (npm run local) e chega aqui como vídeo interativo. */
export default function JogoUnreal({ servidor }: { servidor: string }) {
  const usa = useCallback((tela: RefObject<HTMLDivElement | null>, avisos: Avisos) => useJogo(servidor, tela, avisos), [servidor]);
  return <Jogo usa={usa} outra={{ nome: "Abrir a versão leve, sem Unreal", href: "?leve" }} />;
}

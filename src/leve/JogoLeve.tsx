import { Jogo } from "../jogo/Jogo";
import { useLeve } from "./useLeve";

/** O bairro desenhado aqui mesmo, na placa de vídeo do navegador. Não precisa de Unreal nem de transmissão. */
export default function JogoLeve({ comUnreal }: { comUnreal: boolean }) {
  return <Jogo usa={useLeve} leve outra={comUnreal ? { nome: "Abrir a versão do Unreal", href: "./" } : undefined} />;
}

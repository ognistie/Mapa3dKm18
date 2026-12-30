const D = {
  busca: "M7 12.2a5.2 5.2 0 1 0 0-10.4 5.2 5.2 0 0 0 0 10.4Zm3.8-1.4L14.4 14.4",
  fechar: "M3.5 3.5l9 9m0-9l-9 9",
  rua: "M8 4.2a1.6 1.6 0 1 0 0-3.2 1.6 1.6 0 0 0 0 3.2ZM8 5.6v4.2m0 0L5.6 14.6M8 9.8l2.4 4.8M4.6 8.2 8 5.8l3.4 2.4",
  aerea: "M1.8 6 8 2.6 14.2 6 8 9.4 1.8 6Zm0 4L8 13.4 14.2 10",
  ajustes: "M2 4.6h7m3 0h2M2 11.4h2m3 0h7M10.5 6.4a1.8 1.8 0 1 0 0-3.6 1.8 1.8 0 0 0 0 3.6ZM5.5 13.2a1.8 1.8 0 1 0 0-3.6 1.8 1.8 0 0 0 0 3.6Z",
  ajuda: "M5.8 6a2.2 2.2 0 1 1 3.3 1.9c-.7.4-1.1.8-1.1 1.7m0 2.3v.1M8 14.6A6.6 6.6 0 1 0 8 1.4a6.6 6.6 0 0 0 0 13.2Z",
  copiar: "M5.5 5.5h8v8h-8zM10.5 5.5v-3h-8v8h3",
  seta: "M3 8h10M9 4l4 4-4 4",
  sol: "M8 11a3 3 0 1 0 0-6 3 3 0 0 0 0 6ZM8 1v1.6M8 13.4V15M1 8h1.6M13.4 8H15M3 3l1.2 1.2M11.8 11.8 13 13M13 3l-1.2 1.2M4.2 11.8 3 13",
  lua: "M13.2 9.8A5.8 5.8 0 0 1 6.2 2.8a5.8 5.8 0 1 0 7 7Z",
  chuva: "M4.6 9.4a2.9 2.9 0 0 1-.2-5.8A3.9 3.9 0 0 1 12 4.5a2.5 2.5 0 0 1-.3 4.9ZM5 11.4l-.8 2.2M8.3 11.4l-.8 2.2M11.6 11.4l-.8 2.2",
  pessoa: "M8 7.4a3 3 0 1 0 0-6 3 3 0 0 0 0 6ZM2.6 14.6c.4-3 2.5-4.7 5.4-4.7s5 1.7 5.4 4.7",
  mapa: "M1.8 3.8 6 2l4 1.8L14.2 2v10.2L10 14l-4-1.8L1.8 14V3.8ZM6 2v10.2M10 3.8V14",
} as const;
export function Icone({ n, tam = 16 }: { n: keyof typeof D; tam?: number }) {
  return (
    <svg width={tam} height={tam} viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d={D[n]} />
    </svg>
  );
}

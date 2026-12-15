import { useEffect, useRef, useState } from 'react';
import { GOOGLE_KEY, HOME } from './config';

let sdk: Promise<void> | null = null;
function loadSdk() {
  if (!sdk) sdk = new Promise<void>((resolve, reject) => {
    const script = document.createElement('script');
    const timer = window.setTimeout(() => { script.remove(); sdk = null; reject(new Error('Tempo de conexão excedido.')); }, 25000);
    script.src = `https://maps.googleapis.com/maps/api/js?key=${encodeURIComponent(GOOGLE_KEY)}&loading=async&libraries=maps3d&callback=km18MapsReady`;
    const globals = window as unknown as Record<string, unknown>;
    globals.km18MapsReady = () => { clearTimeout(timer); resolve(); };
    globals.gm_authFailure = () => { clearTimeout(timer); sdk = null; script.remove(); reject(new Error('Chave inválida, API desabilitada, domínio bloqueado ou faturamento ausente. Confira o console do Google Cloud.')); window.dispatchEvent(new Event('km18-google-auth-error')); };
    script.onerror = () => { clearTimeout(timer); script.remove(); sdk = null; reject(new Error('Não foi possível conectar ao Google Maps.')); };
    document.head.appendChild(script);
  });
  return sdk;
}
export default function GoogleMap({ reset }: { reset: number }) {
  const host = useRef<HTMLDivElement>(null);
  const element = useRef<HTMLElement | null>(null);
  const [message, setMessage] = useState('Conectando ao Google Maps 3D…');
  useEffect(() => {
    let active = true;
    const fail = () => { if (active) setMessage('Google Maps indisponível: verifique chave, domínio, API, faturamento e cotas. Retorne ao mapa aberto para continuar.'); };
    window.addEventListener('km18-google-auth-error', fail);
    loadSdk().then(() => {
      if (!active || !host.current) return;
      const map = document.createElement('gmp-map-3d');
      map.setAttribute('center', `${HOME.lat},${HOME.lng},0`);
      map.setAttribute('range', '2200'); map.setAttribute('tilt', '60'); map.setAttribute('heading', '0'); map.setAttribute('mode', 'hybrid');
      map.addEventListener('gmp-error', fail);
      element.current = map; host.current.replaceChildren(map);
      setMessage('Teste 3D: confirme visualmente a cobertura das construções. Camadas próprias disponíveis no mapa aberto.');
    }).catch(e => { if (active) setMessage(e instanceof Error ? e.message : 'Falha ao iniciar Google Maps.'); });
    return () => { active = false; window.removeEventListener('km18-google-auth-error', fail); element.current?.remove(); element.current = null; };
  }, []);
  useEffect(() => { const m = element.current; if (m) { m.setAttribute('center', `${HOME.lat},${HOME.lng},0`); m.setAttribute('range', '2200'); m.setAttribute('tilt', '60'); m.setAttribute('heading', '0'); } }, [reset]);
  return <><div className="map-canvas google-host" ref={host} aria-label="Prova de conceito Google Maps 3D" /><div className="map-status" role="status">{message}</div></>;
}

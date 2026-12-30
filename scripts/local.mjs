// Site local com o Unreal dentro: abre o site, o servidor de sinalizacao e o jogo sem janela. Tudo escuta so em 127.0.0.1.
// Uso: npm run local [-- --sem-abrir] [--largura 1760 --altura 832] [--rastro grava Saved/Traces/site.utrace para engasgo.py]. Usa o pacote de Empacotar.ps1, se existir;
// senao, o Unreal instalado (KM18_UNREAL muda a pasta).
import { spawn } from 'node:child_process';
import { createServer as http } from 'node:http';
import { createServer as tcp } from 'node:net';
import { existsSync } from 'node:fs';
import { createRequire } from 'node:module';
import { homedir } from 'node:os';
import { join, resolve } from 'node:path';
import { createServer } from 'vite';

const exige = createRequire(import.meta.url), EPIC = '@epicgames-ps/lib-pixelstreaming';
const { SignallingServer, InitLogging } = exige(EPIC + 'signalling-ue5.7');
const comum = exige(EPIC + 'common-ue5.7');
comum.Logger.InitLogging(comum.LogLevel.Error, false);
InitLogging({ logDir: '', logMessagesToConsole: 'none', logLevelConsole: 'error', logLevelFile: 'error' });
const HOST = '127.0.0.1', SITE = 5180, TRANSMISSOR = 8888, VISITANTE = 8889;
const opcao = (nome, padrao) => { const i = process.argv.indexOf('--' + nome); return i < 0 ? padrao : process.argv[i + 1]; };
const pacote = join(homedir(), 'Tools', 'KM18_Pacote', 'Windows', 'KM18', 'Binaries', 'Win64', 'KM18.exe');
const editor = [process.env.KM18_UNREAL, join(homedir(), 'Epic Games', 'UE_5.9'), 'C:\\Program Files\\Epic Games\\UE_5.9']
  .filter(Boolean).map((p) => join(p, 'Engine', 'Binaries', 'Win64', 'UnrealEditor.exe')).find(existsSync);
const empacotado = existsSync(pacote), jogo = empacotado ? pacote : editor;

if (!jogo) {
  console.error('Unreal Engine 5.9 não encontrado. Informe a pasta em KM18_UNREAL (veja docs/unreal.md).\nSem o Unreal, o mesmo bairro abre direto no navegador com: npm run leve');
  process.exit(2);
}
for (const porta of [SITE, TRANSMISSOR, VISITANTE])
  await new Promise((ok) => {
    const s = tcp().once('error', () => { console.error(`A porta ${porta} já está em uso. O site local já está aberto em outra janela?`); process.exit(3); });
    s.listen(porta, HOST, () => s.close(ok));
  });

// Outros sites abertos no navegador nao podem se conectar ao jogo.
const origens = new Set([`http://${HOST}:${SITE}`, `http://localhost:${SITE}`]);
const doUnreal = new Set([`http://${HOST}`, `http://${HOST}:${TRANSMISSOR}`]);
const visitantes = http((_, r) => r.writeHead(404).end());
new SignallingServer({
  streamerPort: TRANSMISSOR, httpServer: visitantes, peerOptions: {},
  streamerWsOptions: { host: HOST, verifyClient: ({ origin }) => !origin || doUnreal.has(origin) },
  playerWsOptions: { verifyClient: ({ origin }) => origens.has(origin) },
});
visitantes.listen(VISITANTE, HOST);

process.env.VITE_JOGO = `ws://${HOST}:${VISITANTE}`;
const site = await createServer({ server: { host: HOST, port: SITE, strictPort: true, watch: { ignored: ['**/unreal/**', '**/art/**'] }, open: !process.argv.includes('--sem-abrir') } });
await site.listen();

const processo = spawn(jogo, [
  ...(empacotado ? [] : [resolve('unreal/KM18/KM18.uproject'), '-game', '-nosplash', '-DisablePlugins=PythonScriptPlugin']),
  '-RenderOffscreen', '-Windowed', '-ForceRes', `-ResX=${opcao('largura', 1760)}`, `-ResY=${opcao('altura', 832)}`,
  `-PixelStreamingConnectionURL=ws://${HOST}:${TRANSMISSOR}`, '-PixelStreamingID=KM18', '-PixelStreamingWebRTCFps=60',
  '-ExecCmds=t.MaxFPS 60', '-Unattended',
  ...(process.argv.includes('--rastro') ? ['-trace=cpu,frame,bookmark', '-tracefiletrunc', `-tracefile=${resolve('unreal/KM18/Saved/Traces/site.utrace')}`] : []),
], { stdio: 'ignore' });
let saindo = false;
async function sair(codigo = 0) {
  if (saindo) return;
  saindo = true;
  processo.kill();
  await site.close();
  process.exit(codigo);
}
processo.on('error', (e) => { console.error('O jogo não abriu:', e.message); sair(1); });
processo.on('exit', (c) => { if (!saindo) { console.error(`O jogo fechou (código ${c}).`); sair(1); } });
for (const s of ['SIGINT', 'SIGTERM', 'SIGHUP']) process.on(s, () => sair());

console.log(`\nKM 18 no navegador: http://${HOST}:${SITE}\nO bairro leva cerca de um minuto para aparecer na primeira vez. Ctrl+C fecha tudo.\nVersão leve, sem Unreal: http://${HOST}:${SITE}/?leve`);

import {
  AbsoluteFill,
  Audio,
  Img,
  OffthreadVideo,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import {loadFont} from '@remotion/fonts';
import type {Escena, Palabra, VideoProps} from './types';

// Fuentes incluidas en public/fonts (licencia OFL), para no depender de internet al renderizar.
const anton = 'Anton';
const inter = 'InterXB';
loadFont({family: anton, url: staticFile('fonts/Anton.woff2')});
loadFont({family: inter, url: staticFile('fonts/Inter-ExtraBold.woff2'), weight: '800'});

const AMARILLO = '#FFD400';
const FUNDIDO = 8; // cuadros de fundido entre escenas

// ---------- Imagen con movimiento (Ken Burns) ----------
const Movimiento: React.FC<{escena: Escena; frames: number}> = ({escena, frames}) => {
  const f = useCurrentFrame();
  const p = interpolate(f, [0, frames], [0, 1], {extrapolateRight: 'clamp'});
  let scale = 1.0 + 0.14 * p;
  let x = 0;
  let y = 0;
  if (escena.movimiento === 'zoom_out') scale = 1.14 - 0.14 * p;
  if (escena.movimiento === 'pan_right') {scale = 1.14; x = interpolate(p, [0, 1], [-5, 5]);}
  if (escena.movimiento === 'pan_left') {scale = 1.14; x = interpolate(p, [0, 1], [5, -5]);}
  if (escena.movimiento === 'pan_up') {scale = 1.14; y = interpolate(p, [0, 1], [5, -5]);}
  const opacity = interpolate(f, [0, FUNDIDO], [0, 1], {extrapolateRight: 'clamp'});
  const estilo: React.CSSProperties = {
    width: '100%',
    height: '100%',
    objectFit: 'cover',
    transform: `scale(${scale}) translate(${x}%, ${y}%)`,
  };
  return (
    <AbsoluteFill style={{opacity}}>
      {escena.clip ? (
        <OffthreadVideo src={staticFile(escena.clip)} muted style={{width: '100%', height: '100%', objectFit: 'cover'}} />
      ) : (
        <Img src={staticFile(escena.imagen)} style={estilo} />
      )}
    </AbsoluteFill>
  );
};

// ---------- Subtítulos palabra por palabra ----------
function agrupar(palabras: Palabra[], maxChars: number, maxPalabras = 3): Palabra[][] {
  const grupos: Palabra[][] = [];
  let cur: Palabra[] = [];
  for (const p of palabras) {
    const largo = cur.reduce((n, x) => n + x.w.length + 1, 0) + p.w.length;
    if (cur.length && largo > maxChars) {
      grupos.push(cur);
      cur = [];
    }
    cur.push(p);
    if (cur.length === maxPalabras || /[.,;:?!…]$/.test(p.w)) {
      grupos.push(cur);
      cur = [];
    }
  }
  if (cur.length) grupos.push(cur);
  return grupos;
}

const Subtitulos: React.FC<{palabras: Palabra[]; short: boolean}> = ({palabras, short}) => {
  const frame = useCurrentFrame();
  const {fps, width} = useVideoConfig();
  const t = frame / fps;
  const size = short ? 104 : 72;
  const maxChars = Math.floor((width * 0.82) / (size * 0.5));
  const grupos = agrupar(palabras, maxChars);
  const gi = grupos.findIndex((g, i) => t >= g[0].start && (i + 1 >= grupos.length || t < grupos[i + 1][0].start));
  if (gi < 0) return null;
  const g = grupos[gi];
  if (gi + 1 >= grupos.length && t > g[g.length - 1].end + 0.6) return null;
  const inicioGrupo = Math.round(g[0].start * fps);
  const pop = spring({frame: frame - inicioGrupo, fps, config: {damping: 14, stiffness: 220}, durationInFrames: 8});
  const largo = g.reduce((n, x) => n + x.w.length + 1, -1);
  const fontSize = largo > maxChars ? Math.floor((size * maxChars) / largo) : size;
  return (
    <AbsoluteFill style={{justifyContent: 'flex-end', alignItems: 'center', paddingBottom: short ? '30%' : '8%'}}>
      <div
        style={{
          fontFamily: anton,
          fontSize,
          lineHeight: 1.05,
          textAlign: 'center',
          maxWidth: '86%',
          textTransform: 'uppercase',
          color: 'white',
          WebkitTextStroke: `${short ? 10 : 7}px black`,
          paintOrder: 'stroke fill',
          textShadow: '0 6px 18px rgba(0,0,0,0.6)',
          transform: `scale(${0.85 + 0.15 * pop})`,
        }}
      >
        {g.map((p, i) => {
          const activa = t >= p.start && (i + 1 >= g.length || t < g[i + 1].start);
          return (
            <span key={i} style={{color: activa ? AMARILLO : 'white'}}>
              {p.w}
              {i < g.length - 1 ? ' ' : ''}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// ---------- Cartel del gancho (primeros segundos) ----------
const Gancho: React.FC<{texto: string; short: boolean}> = ({texto, short}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const entra = spring({frame, fps, config: {damping: 12, stiffness: 180}});
  const sale = interpolate(frame, [fps * 2.6, fps * 3], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{alignItems: 'center', paddingTop: short ? '16%' : '5%', opacity: sale}}>
      <div
        style={{
          background: 'white',
          color: 'black',
          fontFamily: inter,
          fontWeight: 800,
          fontSize: short ? 58 : 50,
          lineHeight: 1.15,
          padding: '22px 34px',
          borderRadius: 22,
          maxWidth: '84%',
          textAlign: 'center',
          boxShadow: '0 10px 40px rgba(0,0,0,0.5)',
          transform: `translateY(${(1 - entra) * -40}px) scale(${0.9 + 0.1 * entra})`,
        }}
      >
        {texto}
      </div>
    </AbsoluteFill>
  );
};

// ---------- Barra de progreso ----------
const Progreso: React.FC = () => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  return (
    <AbsoluteFill style={{justifyContent: 'flex-end'}}>
      <div style={{height: 8, width: `${(frame / durationInFrames) * 100}%`, background: AMARILLO, opacity: 0.85}} />
    </AbsoluteFill>
  );
};

export const Historia: React.FC<VideoProps> = (props) => {
  const {fps, durationInFrames} = useVideoConfig();
  const volMusica = props.musicaVolumen ?? 0.3;
  const short = props.formato === 'short';
  return (
    <AbsoluteFill style={{backgroundColor: 'black'}}>
      {props.escenas.map((e, i) => {
        const from = Math.round(e.inicio * fps);
        const frames = Math.round(e.duracion * fps) + (i + 1 < props.escenas.length ? FUNDIDO : 0);
        return (
          <Sequence key={i} from={from} durationInFrames={frames}>
            <Movimiento escena={e} frames={frames} />
          </Sequence>
        );
      })}
      {/* viñeta para que el texto siempre se lea */}
      <AbsoluteFill
        style={{background: 'radial-gradient(ellipse at center, rgba(0,0,0,0) 45%, rgba(0,0,0,0.65) 100%)'}}
      />
      <AbsoluteFill
        style={{background: 'linear-gradient(to bottom, rgba(0,0,0,0) 55%, rgba(0,0,0,0.45) 100%)'}}
      />
      <Subtitulos palabras={props.palabras} short={short} />
      <Sequence durationInFrames={Math.round(fps * 3)}>
        <Gancho texto={props.gancho} short={short} />
      </Sequence>
      <Progreso />
      {props.audio ? <Audio src={staticFile(props.audio)} /> : null}
      {props.musica ? <Audio
          src={staticFile(props.musica)}
          loop
          volume={(f) =>
            volMusica *
            interpolate(f, [0, fps, durationInFrames - fps * 1.5, durationInFrames], [0, 1, 1, 0], {
              extrapolateLeft: 'clamp',
              extrapolateRight: 'clamp',
            })
          }
        /> : null}
    </AbsoluteFill>
  );
};

import React, {useMemo} from 'react';
import {
  AbsoluteFill,
  Audio,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import type {Escena, Palabra, VideoProps} from './types';
import './fuentes';

// Formato animado: todo se dibuja con código (fondo de plano técnico, dibujos SVG, flechas, etiquetas).
// Cada escena trae un SVG de 1080x1080. Sus elementos se animan con atributos:
//   data-a  = fade | pop | draw | up | down | left | right | grow | pulse | float | blink | spin | shake
//   data-in = segundo (desde que empieza la escena) en que aparece; data-d = duración; data-out = segundo en que se va
// Guía para escribir escenas: docs/formato-animado.md

const AMARILLO = '#FFC83D';
const VERDE = '#3DDC84';
const ROJO = '#FF4D4D';
const FONDO_1 = '#0E2347';
const FONDO_2 = '#050B18';
const FUENTE = 'InterXB';

// ---------- Fondo tipo plano técnico ----------
const Fondo: React.FC = () => {
  const frame = useCurrentFrame();
  const dy = (frame * 0.4) % 60;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 45%, ${FONDO_1} 0%, ${FONDO_2} 75%)`}} />
      <AbsoluteFill
        style={{
          backgroundImage:
            'linear-gradient(rgba(120,170,255,0.06) 2px, transparent 2px), linear-gradient(90deg, rgba(120,170,255,0.06) 2px, transparent 2px)',
          backgroundSize: '60px 60px',
          backgroundPosition: `0 ${dy}px`,
          maskImage: 'radial-gradient(ellipse at 50% 50%, black 30%, transparent 80%)',
          WebkitMaskImage: 'radial-gradient(ellipse at 50% 50%, black 30%, transparent 80%)',
        }}
      />
    </AbsoluteFill>
  );
};

// ---------- Motor de animación del SVG ----------
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

function animar(base: Document, t: number, fps: number): string {
  const doc = base.cloneNode(true) as Document;
  const nodos = Array.from(doc.querySelectorAll('[data-a]')) as SVGElement[];
  for (const el of nodos) {
    const tipos = (el.getAttribute('data-a') || 'fade').split(/\s+/);
    const tin = parseFloat(el.getAttribute('data-in') || '0');
    const dur = parseFloat(el.getAttribute('data-d') || '0.5');
    const tout = el.getAttribute('data-out');
    const p = interpolate(t, [tin, tin + dur], [0, 1], clamp);
    const sp = spring({frame: Math.round((t - tin) * fps), fps, config: {damping: 12, stiffness: 160}});
    let opacity = 1;
    const tr: string[] = [];
    let origen = 'center';
    for (const tipo of tipos) {
      if (tipo === 'fade') opacity *= p;
      if (tipo === 'pop') {
        opacity *= p > 0 ? 1 : 0;
        tr.push(`scale(${t < tin ? 0 : sp})`);
      }
      if (tipo === 'up') {opacity *= p; tr.push(`translateY(${(1 - sp) * 80}px)`);}
      if (tipo === 'down') {opacity *= p; tr.push(`translateY(${(sp - 1) * 80}px)`);}
      if (tipo === 'left') {opacity *= p; tr.push(`translateX(${(1 - sp) * 120}px)`);}
      if (tipo === 'right') {opacity *= p; tr.push(`translateX(${(sp - 1) * 120}px)`);}
      if (tipo === 'grow') {origen = 'bottom'; tr.push(`scaleY(${p})`);}
      if (tipo === 'pulse' && t >= tin) tr.push(`scale(${1 + 0.06 * Math.sin((t - tin) * 5)})`);
      if (tipo === 'float' && t >= tin) tr.push(`translateY(${Math.sin((t - tin) * 2.2) * 10}px)`);
      if (tipo === 'shake' && t >= tin) tr.push(`translateX(${Math.sin((t - tin) * 40) * 4}px)`);
      if (tipo === 'spin' && t >= tin) tr.push(`rotate(${(t - tin) * 40}deg)`);
      if (tipo === 'blink' && t >= tin) opacity *= 0.55 + 0.45 * Math.abs(Math.cos((t - tin) * 3));
      if (tipo === 'draw') {
        const trazos = el.tagName === 'g' ? (Array.from(el.querySelectorAll('path,line,polyline,polygon,rect,circle,ellipse')) as SVGElement[]) : [el];
        for (const s of trazos) {
          s.setAttribute('pathLength', '1');
          s.setAttribute('stroke-dasharray', '1');
          s.setAttribute('stroke-dashoffset', String(1 - p));
        }
        if (t < tin) opacity = 0;
      }
    }
    if (tout) opacity *= interpolate(t, [parseFloat(tout), parseFloat(tout) + 0.3], [1, 0], clamp);
    const previo = el.getAttribute('style') || '';
    el.setAttribute(
      'style',
      `${previo};opacity:${opacity.toFixed(3)};transform-box:fill-box;transform-origin:${origen};transform:${tr.join(' ') || 'none'}`,
    );
  }
  return new XMLSerializer().serializeToString(doc.documentElement);
}

const Dibujo: React.FC<{svg: string; frames: number}> = ({svg, frames}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const base = useMemo(() => {
    const limpio = svg.includes('xmlns') ? svg : svg.replace('<svg', '<svg xmlns="http://www.w3.org/2000/svg"');
    return new DOMParser().parseFromString(limpio, 'image/svg+xml');
  }, [svg]);
  const html = animar(base, frame / fps, fps);
  const entra = interpolate(frame, [0, 8], [0, 1], clamp);
  const zoom = interpolate(frame, [0, frames], [1, 1.05], clamp);
  return (
    <AbsoluteFill style={{top: 400, height: 1080, opacity: entra, transform: `scale(${zoom})`}}>
      <div style={{width: 1080, height: 1080}} dangerouslySetInnerHTML={{__html: html}} />
    </AbsoluteFill>
  );
};

// ---------- Titular y etiqueta de sección ----------
const Titular: React.FC<{texto: string; seccion?: string | null}> = ({texto, seccion}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const sp = spring({frame, fps, config: {damping: 14, stiffness: 180}});
  const partes = texto.split(/(\*[^*]+\*)/g).filter(Boolean);
  return (
    <AbsoluteFill style={{alignItems: 'center', paddingTop: 150}}>
      {seccion ? (
        <div
          style={{
            fontFamily: FUENTE,
            fontSize: 30,
            color: 'white',
            background: 'rgba(255,255,255,0.08)',
            border: '2px solid rgba(255,255,255,0.18)',
            borderRadius: 12,
            padding: '8px 20px',
            marginBottom: 26,
            opacity: sp,
          }}
        >
          {seccion}
        </div>
      ) : null}
      <div
        style={{
          fontFamily: FUENTE,
          fontSize: 64,
          lineHeight: 1.08,
          color: 'white',
          textAlign: 'center',
          textTransform: 'uppercase',
          maxWidth: '86%',
          textShadow: '0 6px 24px rgba(0,0,0,0.6)',
          transform: `translateY(${(1 - sp) * -30}px)`,
          opacity: sp,
        }}
      >
        {partes.map((p, i) =>
          p.startsWith('*') ? (
            <span key={i} style={{color: AMARILLO}}>
              {p.slice(1, -1)}
            </span>
          ) : (
            <span key={i}>{p}</span>
          ),
        )}
      </div>
    </AbsoluteFill>
  );
};

// ---------- Subtítulos: palabra activa en caja amarilla ----------
function agrupar(palabras: Palabra[], maxChars = 22, maxPalabras = 3): Palabra[][] {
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

const Subtitulos: React.FC<{palabras: Palabra[]}> = ({palabras}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const grupos = useMemo(() => agrupar(palabras), [palabras]);
  const gi = grupos.findIndex((g, i) => t >= g[0].start && (i + 1 >= grupos.length || t < grupos[i + 1][0].start));
  if (gi < 0) return null;
  const g = grupos[gi];
  if (gi + 1 >= grupos.length && t > g[g.length - 1].end + 0.6) return null;
  const pop = spring({frame: frame - Math.round(g[0].start * fps), fps, config: {damping: 14, stiffness: 240}, durationInFrames: 6});
  return (
    <AbsoluteFill style={{justifyContent: 'flex-start', alignItems: 'center', paddingTop: 1520}}>
      <div
        style={{
          fontFamily: FUENTE,
          fontSize: 68,
          lineHeight: 1.25,
          color: 'white',
          textAlign: 'center',
          maxWidth: '88%',
          textShadow: '0 4px 14px rgba(0,0,0,0.8)',
          transform: `scale(${0.9 + 0.1 * pop})`,
        }}
      >
        {g.map((p, i) => {
          const activa = t >= p.start && (i + 1 >= g.length || t < g[i + 1].start);
          return (
            <React.Fragment key={i}>
              <span
                style={{
                  background: activa ? AMARILLO : 'transparent',
                  color: activa ? '#111' : 'white',
                  borderRadius: 12,
                  padding: '0 10px',
                  textShadow: activa ? 'none' : undefined,
                }}
              >
                {p.w}
              </span>
              {i < g.length - 1 ? ' ' : ''}
            </React.Fragment>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

const Progreso: React.FC = () => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  return (
    <AbsoluteFill style={{justifyContent: 'flex-end'}}>
      <div style={{height: 8, width: `${(frame / durationInFrames) * 100}%`, background: AMARILLO, opacity: 0.9}} />
    </AbsoluteFill>
  );
};

export const Animado: React.FC<VideoProps> = (props) => {
  const {fps, durationInFrames} = useVideoConfig();
  const volMusica = props.musicaVolumen ?? 0.5;
  // el titular se queda hasta que otra escena traiga uno nuevo (como en la referencia)
  let titular = props.gancho;
  let seccion: string | null | undefined = null;
  const vigentes = props.escenas.map((e: Escena) => {
    if (e.titulo) titular = e.titulo;
    if (e.seccion !== undefined) seccion = e.seccion;
    return {titular, seccion};
  });
  return (
    <AbsoluteFill style={{backgroundColor: FONDO_2}}>
      <Fondo />
      {props.escenas.map((e, i) => {
        const from = Math.round(e.inicio * fps);
        const frames = Math.round(e.duracion * fps);
        const nuevoTitular = i === 0 || vigentes[i].titular !== vigentes[i - 1].titular || vigentes[i].seccion !== vigentes[i - 1].seccion;
        return (
          <React.Fragment key={i}>
            <Sequence from={from} durationInFrames={frames + (i + 1 < props.escenas.length ? 6 : 0)}>
              {e.dibujo ? <Dibujo svg={e.dibujo} frames={frames} /> : null}
            </Sequence>
            {nuevoTitular ? (
              <Sequence from={from} durationInFrames={titularDur(props.escenas, vigentes, i, fps)}>
                <Titular texto={vigentes[i].titular} seccion={vigentes[i].seccion} />
              </Sequence>
            ) : null}
          </React.Fragment>
        );
      })}
      <Subtitulos palabras={props.palabras} />
      <Progreso />
      {props.audio ? <Audio src={staticFile(props.audio)} /> : null}
      {props.musica ? (
        <Audio
          src={staticFile(props.musica)}
          loop
          volume={(f) =>
            volMusica * interpolate(f, [0, fps, durationInFrames - fps * 1.5, durationInFrames], [0, 1, 1, 0], clamp)
          }
        />
      ) : null}
    </AbsoluteFill>
  );
};

function titularDur(
  escenas: Escena[],
  vigentes: {titular: string; seccion: string | null | undefined}[],
  i: number,
  fps: number,
): number {
  let j = i + 1;
  while (j < escenas.length && vigentes[j].titular === vigentes[i].titular && vigentes[j].seccion === vigentes[i].seccion) j++;
  const fin = j < escenas.length ? escenas[j].inicio : escenas[escenas.length - 1].inicio + escenas[escenas.length - 1].duracion + 1;
  return Math.max(1, Math.round((fin - escenas[i].inicio) * fps));
}

export const COLORES = {AMARILLO, VERDE, ROJO};

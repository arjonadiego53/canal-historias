export type Escena = {
  imagen: string;
  clip?: string | null;
  inicio: number; // segundos
  duracion: number; // segundos
  movimiento: 'zoom_in' | 'zoom_out' | 'pan_left' | 'pan_right' | 'pan_up';
  // formato animado (dibujado con código)
  dibujo?: string | null; // SVG 1080x1080 con data-a / data-in para animar
  titulo?: string | null; // titular de arriba; *palabra* va en color
  seccion?: string | null; // etiqueta chica, ej. "1 · El origen"
};

export type Palabra = {w: string; start: number; end: number};

export type VideoProps = {
  titulo: string;
  gancho: string;
  formato: 'short' | 'largo';
  audio: string;
  musica?: string | null;
  musicaVolumen?: number;
  visual?: 'imagenes' | 'animado';
  escenas: Escena[];
  palabras: Palabra[];
  duracion: number; // segundos totales
};

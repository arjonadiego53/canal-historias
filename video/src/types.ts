export type Escena = {
  imagen: string;
  clip?: string | null;
  inicio: number; // segundos
  duracion: number; // segundos
  movimiento: 'zoom_in' | 'zoom_out' | 'pan_left' | 'pan_right' | 'pan_up';
};

export type Palabra = {w: string; start: number; end: number};

export type VideoProps = {
  titulo: string;
  gancho: string;
  formato: 'short' | 'largo';
  audio: string;
  musica?: string | null;
  musicaVolumen?: number;
  escenas: Escena[];
  palabras: Palabra[];
  duracion: number; // segundos totales
};

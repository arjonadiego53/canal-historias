import {Composition} from 'remotion';
import {Historia} from './Historia';
import {Animado} from './Animado';
import type {VideoProps} from './types';

const FPS = 30;

const ejemplo: VideoProps = {
  titulo: 'AM NO odia a los humanos por lo que crees',
  gancho: 'AM NO odia a los humanos por lo que crees',
  formato: 'short',
  audio: '',
  musica: null,
  escenas: [],
  palabras: [],
  duracion: 5,
};

export const RemotionRoot: React.FC = () => (
  <>
    {(['short', 'largo'] as const).map((formato) => (
      <Composition
        key={formato}
        id={formato === 'short' ? 'Short' : 'Largo'}
        component={Historia}
        fps={FPS}
        width={formato === 'short' ? 1080 : 1920}
        height={formato === 'short' ? 1920 : 1080}
        durationInFrames={FPS * 5}
        defaultProps={{...ejemplo, formato}}
        calculateMetadata={({props}) => ({
          durationInFrames: Math.max(1, Math.ceil(props.duracion * FPS)),
        })}
      />
    ))}
    <Composition
      id="Animado"
      component={Animado}
      fps={FPS}
      width={1080}
      height={1920}
      durationInFrames={FPS * 5}
      defaultProps={{...ejemplo, visual: 'animado' as const}}
      calculateMetadata={({props}) => ({
        durationInFrames: Math.max(1, Math.ceil(props.duracion * FPS)),
      })}
    />
  </>
);

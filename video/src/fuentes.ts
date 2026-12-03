import {staticFile} from 'remotion';
import {loadFont} from '@remotion/fonts';

// Fuentes incluidas en public/fonts (licencia OFL), para no depender de internet al renderizar.
loadFont({family: 'Anton', url: staticFile('fonts/Anton.woff2')});
loadFont({family: 'InterXB', url: staticFile('fonts/Inter-ExtraBold.woff2'), weight: '800'});

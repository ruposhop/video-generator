import {Config} from '@remotion/cli/config';

Config.setVideoImageFormat('jpeg');
Config.setJpegQuality(95);
Config.setOverwriteOutput(true);
// ANGLE gives working WebGL on Windows for the Three.js scenes later.
Config.setChromiumOpenGlRenderer('angle');

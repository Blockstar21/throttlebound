// Shared bits: maths, the packed mesh loader, and the light and air that every surface in the game uses.
import * as T from '../lib/three.module.min.js';
import { clamp, lerp, ss, damp, wrap, TAU, rng, noise2, fbm, spline } from './core0.js';
export { T, clamp, lerp, ss, damp, wrap, TAU, rng, noise2, fbm, spline };

export const U = { uTime: { value: 0 }, uSunD: { value: new T.Vector3(.3, .2, .9).normalize() }, uSunC: { value: new T.Color(1, .6, .35) }, uFogC: { value: new T.Color(.30, .34, .44) }, uFogS: { value: new T.Color(1.1, .55, .28) }, uFogP: { value: new T.Vector4(.0016, .012, 0, .92) }, uFogN: { value: .35 }, uLamp: { value: Array.from({ length: 8 }, () => new T.Vector4(0, -99, 0, 0)) }, uLampC: { value: new T.Color(1, .72, .42) }, uHP: { value: new T.Vector3(0, -99, 0) }, uHD: { value: new T.Vector3(0, 0, -1) }, uHI: { value: 0 }, uGrade: { value: new T.Vector4(1, 1.06, 1, 0) }, uTintS: { value: new T.Color(.96, .99, 1.07) }, uTintH: { value: new T.Color(1.05, 1, .94) }, uLive: { value: null }, uLiveK: { value: 0 }, uNoise: { value: null }, uCop: { value: Array.from({ length: 2 }, () => new T.Vector4(0, -99, 0, 0)) } };
// ---- air: height fog that thickens low down, drifts, and glows toward the sun
const C = T.ShaderChunk;
C.fog_pars_vertex = '#ifdef USE_FOG\n varying vec3 vW;\n#endif';
C.fog_vertex = `#ifdef USE_FOG
 vec4 wq = vec4( transformed, 1.0 );
 #ifdef USE_INSTANCING
  wq = instanceMatrix * wq;
 #endif
 vW = ( modelMatrix * wq ).xyz;
#endif`;
export const AIR = `uniform float uTime; uniform vec3 uSunD, uSunC, uFogC, uFogS; uniform vec4 uFogP; uniform float uFogN;
vec3 airOver( vec3 c, vec3 p, vec3 eye ) { vec3 r = p - eye; float L = length( r ) + 1e-4; vec3 d = r / L; float f = uFogP.y, dy = r.y * f, e = exp( -max( eye.y - uFogP.z, -4. ) * f ); float k = abs( dy ) > .001 ? ( 1. - exp( -dy ) ) / dy : 1.; float od = uFogP.x * L * ( .35 + 2.6 * e * k ); 
 #ifndef CHEAP_AIR
 od *= 1. + uFogN * ( sin( p.x * .013 + uTime * .11 + sin( p.z * .017 ) * 1.7 ) * sin( p.z * .011 - uTime * .07 + p.y * .05 ) );
 #endif
 float a = min( 1. - exp( -od ), uFogP.w ); float s = max( dot( d, uSunD ), 0. ); vec3 g = uFogC + uFogS * ( .16 * s * s + .75 * pow( s, 10. ) + 1.2 * pow( s, 60. ) ); return mix( c, g, a ); }`;
C.fog_pars_fragment = '#ifdef USE_FOG\n varying vec3 vW;\n' + AIR + '\n#endif';
C.fog_fragment = '#ifdef USE_FOG\n gl_FragColor.rgb = airOver( gl_FragColor.rgb, vW, cameraPosition );\n#endif';
// ---- film: tone curve and color grade, the same on every screen
export const FILM = `uniform vec4 uGrade; uniform vec3 uTintS, uTintH;
vec3 film( vec3 c ) { c *= uGrade.x * .92; c = max( c, 0. ); const mat3 A = mat3( .59719, .07600, .02840, .35458, .90834, .13383, .04823, .01566, .83777 ), B = mat3( 1.60475, -.10208, -.00327, -.53108, 1.10813, -.07276, -.07367, -.00605, 1.07602 ); c = A * c; c = ( c * ( c + .0245786 ) - .000090537 ) / ( c * ( .983729 * c + .4329510 ) + .238081 ); c = clamp( B * c, 0., 1. ); float l = dot( c, vec3( .2126, .7152, .0722 ) ); c = mix( vec3( l ), c, uGrade.y ); c *= mix( uTintS, uTintH, smoothstep( .05, .65, l ) ); return clamp( c, 0., 1. ); }`;
C.tonemapping_pars_fragment = C.tonemapping_pars_fragment.replace('vec3 CustomToneMapping( vec3 color ) { return color; }', FILM + '\nvec3 CustomToneMapping( vec3 color ) { return film( color * toneMappingExposure ); }');
// ---- light from street lamps, headlights and patrol lights, for any surface that asks
export const LAMPS = `uniform vec4 uLamp[8]; uniform vec3 uLampC; uniform vec3 uHP, uHD; uniform float uHI; uniform vec4 uCop[2];
float ggxL( vec3 N, vec3 V, vec3 L, float r ) { vec3 H = normalize( V + L ); float a = r * r, a2 = a * a, nh = max( dot( N, H ), 0. ), d = nh * nh * ( a2 - 1. ) + 1.; float lh = max( dot( L, H ), .06 ); return a2 / ( 12.566 * d * d * lh * lh * ( r + .5 ) + 1e-5 ); }
vec3 nightLight( vec3 p, vec3 N, vec3 V, vec3 dif, float f0, float r ) { vec3 o = vec3( 0. ); 
 for ( int i = 0; i < NL; i ++ ) { vec3 l = uLamp[ i ].xyz - p; float d2 = dot( l, l ), k = uLamp[ i ].w; l *= inversesqrt( d2 ); float nl = max( dot( N, l ), 0. ); float att = k * smoothstep( -.1, .75, l.y ) / ( d2 + 6. ); o += uLampC * att * nl * ( dif + f0 * ggxL( N, V, l, r ) * 3.0 ); }
 if ( uHI > 0. ) { vec3 l = uHP - p; float d2 = dot( l, l ); l *= inversesqrt( d2 ); float c = dot( -l, uHD ), nl = max( dot( N, l ), 0. ); float cone = smoothstep( .80, .985, c ) * ( .35 + .65 * smoothstep( .93, .995, c ) ); o += vec3( 1., .95, .86 ) * uHI * cone * ( nl * .8 + .10 ) / ( d2 * .5 + 18. ) * ( dif + f0 * ggxL( N, V, l, max( r, .3 ) ) ); }
 for ( int i = 0; i < 2; i ++ ) if ( uCop[ i ].w != 0. ) { vec3 l = uCop[ i ].xyz - p; float d2 = dot( l, l ); l *= inversesqrt( d2 ); float w = uCop[ i ].w; vec3 cc = w > 0. ? vec3( 1., .06, .05 ) : vec3( .05, .16, 1. ); o += cc * abs( w ) * ( max( dot( N, l ), 0. ) * .8 + .2 ) / ( d2 + 8. ) * dif; }
 return o; }`;
// hook my own code into three's standard surfaces
export function patch(m, o = {}, key = '') { m.defines = { ...(m.defines || {}), NL: patch.low ? 4 : 8, ...(o.defines || {}) }; if (patch.low) m.defines.CHEAP_AIR = 1; const un = { ...U, ...(o.uniforms || {}) }; m.userData.u = un; m.onBeforeCompile = s => { Object.assign(s.uniforms, un); let v = s.vertexShader, f = s.fragmentShader; if (o.vPars) v = v.replace('#include <common>', '#include <common>\n' + o.vPars); if (o.vNormal) v = v.replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\n' + o.vNormal); if (o.vBegin) v = v.replace('#include <begin_vertex>', '#include <begin_vertex>\n' + o.vBegin); if (o.vEnd) v = v.replace(/\}\s*$/, o.vEnd + '\n}'); // fog's own pieces must come first so that p and air are there
    f = f.replace('#include <fog_pars_fragment>', ''); f = f.replace('#include <common>', '#include <common>\n#include <fog_pars_fragment>\n' + (o.lamps ? LAMPS : '') + '\n' + (o.fPars || '')); if (o.color) f = f.replace('#include <color_fragment>', '#include <color_fragment>\n' + o.color); if (o.rough) f = f.replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n' + o.rough); if (o.metal) f = f.replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\n' + o.metal); if (o.normal) f = f.replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n' + o.normal); if (o.glow) f = f.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n' + o.glow); if (o.ao) f = f.replace('#include <aomap_fragment>', '#include <aomap_fragment>\n' + o.ao); if (o.end) f = f.replace('#include <opaque_fragment>', o.end + '\n#include <opaque_fragment>'); s.vertexShader = v; s.fragmentShader = f }; m.customProgramCacheKey = () => key + (patch.low ? 'L' : 'H') + JSON.stringify(m.defines); return m }
patch.low = false;
export const WN = 'inverseTransformDirection( normal, viewMatrix )';
// packed meshes, see tools/carlib.mjs
export async function loadPack(url) { const b = await (await fetch(url)).arrayBuffer(), n = new DataView(b).getUint32(0, true), H = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))), o = 4 + n, out = {}; for (const k in H.m) { const m = H.m[k], P = new Uint16Array(b, o + m.p, m.n * 4), F = new Float32Array(m.n * 3); for (let i = 0; i < m.n; i++) for (let q = 0; q < 3; q++) F[i * 3 + q] = m.lo[q] + P[i * 4 + q] / 65535 * (m.hi[q] - m.lo[q]); const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(F, 3)); g.setAttribute('normal', new T.BufferAttribute(new Int8Array(b, o + m.q, m.n * 4), 4, true)); g.setAttribute('part', new T.BufferAttribute(new Uint8Array(b, o + m.c, m.n * 4), 4)); g.setIndex(new T.BufferAttribute(m.w === 2 ? new Uint16Array(b, o + m.i, m.ni) : new Uint32Array(b, o + m.i, m.ni), 1)); g.computeBoundingSphere(); g.computeBoundingBox(); g.userData = m.info || {}; out[k] = g } return out }
// small runtime mesh joiner
export function join(L, attrs = ['position', 'normal']) { let nv = 0, ni = 0; for (const g of L) { nv += g.attributes.position.count; ni += g.index ? g.index.count : g.attributes.position.count } const o = new T.BufferGeometry(), ix = new Uint32Array(ni); for (const a of attrs) { const s = L[0].attributes[a].itemSize, arr = new Float32Array(nv * s); let q = 0; for (const g of L) { const A = g.attributes[a]; for (let i = 0; i < A.count; i++) for (let c = 0; c < s; c++) arr[q++] = A.getComponent(i, c) } o.setAttribute(a, new T.BufferAttribute(arr, s)) } let b = 0, q = 0; for (const g of L) { const n = g.attributes.position.count; if (g.index) for (let i = 0; i < g.index.count; i++) ix[q++] = g.index.array[i] + b; else for (let i = 0; i < n; i++) ix[q++] = i + b; b += n } o.setIndex(new T.BufferAttribute(ix, 1)); return o }

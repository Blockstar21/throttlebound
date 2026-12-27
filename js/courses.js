// The two tracks: their line on the map, their walls, and what grows and stands beside them. Everything here is made up.
import { ss } from './core0.js';
export const COURSES = {
  cape: { id: 'cape', name: 'Cape Ferrow', place: 'Coast and mountain road, last sun', type: 'street', w: 6.2, wall: 9.2, laps: 3, dirt: false,
    pts: [[6, 330, 6], [-6, 200, 6], [-20, 60, 7.5], [-52, -70, 11], [-88, -210, 16], [-74, -350, 23], [-112, -480, 30], [-116, -600, 36], [-40, -690, 42], [80, -720, 47], [178, -690, 52], [205, -600, 56], [150, -530, 60], [170, -440, 65], [262, -420, 70], [350, -482, 76], [450, -470, 80], [492, -370, 81], [440, -270, 78], [352, -205, 71], [330, -110, 63], [400, -20, 55], [474, 70, 46], [462, 180, 36], [370, 226, 29], [300, 290, 22], [316, 390, 15], [270, 480, 10], [150, 520, 7], [48, 470, 6]],
    walls: (u, T, i) => { const z = T.z[i], x = T.x[i]; if (z > 130 && x < 60) return [8.0, 9.6]; return [8.6, 8.6] } },
  gulch: { id: 'gulch', name: 'Copper Gulch', place: 'Desert canyon, dry dirt', type: 'offroad', w: 6.4, wall: 15, laps: 3, dirt: true, bank: 5, maxBank: .16,
    pts: [[0, 0, 4], [0, -120, 4], [10, -240, 6], [70, -330, 10], [170, -340, 15], [230, -270, 18], [220, -170, 16], [280, -90, 14], [380, -100, 18], [470, -40, 24], [480, 70, 26], [400, 130, 20], [300, 110, 14], [220, 170, 11], [240, 270, 13], [180, 350, 13], [80, 340, 9], [40, 250, 5], [10, 130, 4]],
    jumps: [{ at: .065, h: 1.25, up: 14, flat: 1, down: 11, v: 29 }, { at: .325, h: 1.5, up: 14, flat: 5, down: 11, v: 27 }, { at: .60, h: 1.2, up: 13, flat: 1, down: 11, v: 26 }], whoops: [{ at: .845, len: 58, gap: 7.2, v: 21 }], creek: { at: .455, len: 13 }, walls: () => [15, 15] } };

// Change the game's name here (and in index.html + manifest.webmanifest).
// Never change SAVE_ID: it is where everyone's progress lives, whatever the game is called.
export const TITLE = 'Throttlebound', SAVE_ID = 'all-racing-one', VERSION = 1;
// The public address the Share button sends. The button only shows on that public address, or everywhere if LINK_LIVE is set to true.
export const LINK = 'https://blockstar21.github.io/throttlebound/', LINK_LIVE = /(^|\.)github\.io$/.test(globalThis.location?.hostname || '');
export const PATROL = 'Ferrow Coast Patrol';
// Every kind of racing. A kind joins the menu for real when ready is true and it has a course and vehicles.
export const TYPES = [
  { id: 'street', name: 'Street', line: 'Souped-up cars on a sunset coast road', ready: true, course: 'cape', cars: ['kestrel', 'marauder', 'vantage9'], rivals: ['kestrel', 'marauder', 'vantage9'], nitro: true, cops: true },
  { id: 'offroad', name: 'Buggies', group: 'Off-road', line: 'Long-travel springs, jumps and whoops', ready: true, course: 'gulch', cars: ['buggy', 'badger'], rivals: ['buggy', 'badger'], nitro: false },
  { id: 'dirtbike', name: 'Dirt bikes', group: 'Off-road', line: 'Lean into corners, clear the jumps', ready: true, course: 'moto', cars: ['cricket', 'gila'], rivals: ['cricket', 'gila'], nitro: false, ride: 'Bike' },
  { id: 'stock', name: 'Stock cars', line: 'Pack racing on a steep banked oval', ready: true, course: 'oval', cars: ['ironside', 'cormorant'], rivals: ['ironside', 'cormorant'], nitro: false },
  { id: 'open', name: 'Open-wheel', line: 'Winged single-seaters on a fast circuit', ready: true, course: 'ring', cars: ['merlin', 'tempest'], rivals: ['merlin', 'tempest'], nitro: false }];

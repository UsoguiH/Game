// Everything the site says. Edit this file only.
export const content = {
  name: 'Usogui',
  headline: 'I’m Usogui. I design & build games.',
  // the three words that light up in the second line, with the glyph that plays before each
  work: ['visuals', 'code', 'motion'],
  about: [
    'I make **3D games** and interactive sites that run straight in the browser, with no install and no build step.',
    'My latest is **Under Tallow Row**, a third-person dungeon game: goblins, loot, a market street and floors that get harder each time you go down.',
    'This site is a machine you can poke. Everything on it opens something.',
  ],
  stack: [
    ['Design', ['Interfaces', 'HUDs', 'Icons', 'Lighting', 'Blender']],
    ['Code', ['JavaScript', 'three.js', 'WebGL', 'Shaders', 'Python']],
    ['Motion', ['Rigs', 'Animation blending', 'Cloth', 'UI timing']],
  ],
  // Leave url empty and the icon says it is not linked yet.
  socials: [
    { id: 'x', label: 'X', handle: '', url: '' },
    { id: 'discord', label: 'Discord', handle: '', url: '' },
    { id: 'github', label: 'GitHub', handle: 'UsoguiH', url: 'https://github.com/UsoguiH' },
  ],
  email: '',          // e.g. 'you@example.com'; shown at the coin slot with a copy button
  cvFile: '',         // e.g. 'cv.pdf'; adds a Download button to the CV page
  projects: [
    { name: 'Under Tallow Row', text: 'Third-person dungeon game for the browser, made with three.js.', url: 'https://github.com/UsoguiH/Game', images: ['row-market', 'row-hall', 'row-crest', 'row-sump', 'row-title'] },
    { name: 'Arcade cabinet', text: 'A cabinet that draws itself as a blueprint, then gets painted by three cursors.', url: '#arcade', images: ['arcade-home', 'arcade-blue', 'arcade-paint', 'arcade-spin'] },
    { name: 'Cable robot', text: 'A small robot on cables that swings, blinks and keeps an eye on your pointer.', url: '#robot', images: ['robot-home', 'robot-blue', 'robot-paint', 'robot-spin'] },
    { name: 'Tallow Row gear', text: 'Item icons for the game’s pack and shops, rendered in Blender.', url: 'https://github.com/UsoguiH/Game', images: ['gear-1', 'gear-2', 'gear-3'] },
  ],
  // the six arcade buttons, in order
  sections: [
    { id: 'about', label: 'About' }, { id: 'stack', label: 'Stack' }, { id: 'work', label: 'Projects' },
    { id: 'cv', label: 'CV' }, { id: 'socials', label: 'Socials' }, { id: 'contact', label: 'Contact' },
  ],
};

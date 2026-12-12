const pattern = process.argv[2];
const word = process.argv[3];

if (!pattern || !word) {
  console.log(0);
  process.exit(0);
}

const patternParts = pattern.split(' ');
const wordLower = word.toLowerCase();

if (patternParts.length !== wordLower.length) {
  console.log(0);
  process.exit(0);
}

let matches = true;
for (let i = 0; i < patternParts.length; i++) {
  const p = patternParts[i];
  const w = wordLower[i];
  if (p !== '_' && p !== w) {
    matches = false;
    break;
  }
}

console.log(matches ? 1 : 0);

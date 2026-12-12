const LOCAL = process.argv[2];
const RED = process.argv[3];

if (LOCAL !== 'ok') {
  console.log('corregir');
} else if (RED === '1') {
  console.log('nube');
} else {
  console.log('local');
}

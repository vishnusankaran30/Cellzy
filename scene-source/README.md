`scene.js` is the source of `../scene.bundle.js`. You need this only to change the 3D board:

```bash
npm install three esbuild
npx esbuild scene.js --bundle --minify --format=iife --outfile=../scene.bundle.js
```

#!/usr/bin/env node
'use strict';

/*
 * Zeta - patch electron-builder : extraction de l'uninstaller NSIS SANS wine.
 *
 * Pourquoi : eb 26.x fait tourner l'installeur sous wine (Linux) pour en
 * extraire le stub de desinstallation — mais le toolset wine embarque est
 * incomplet et un systeme wine n'est pas garanti. Or electron-builder possede
 * DEJA l'extracteur pur JS (nsisUtil.UninstallerReader, branche macOS
 * Catalina) : on l'essaie d'abord sur Linux, wine ne sert que de repli.
 *
 * A lancer une fois apres `npm install` quand on construit depuis Linux :
 *   node scripts/patch-electron-builder.js
 * (idempotent ; aucun effet sous Windows/macos)
 */

const fs = require('fs');
const path = require('path');

const target = path.join(__dirname, '..', 'node_modules', 'app-builder-lib',
  'out', 'targets', 'nsis', 'NsisTarget.js');

const MARKER = 'ZETA_WINE_FREE_NSIS';

const oldBlock = `        else {
            const wineVm = new WineVm_1.WineVmManager((_a = packager.config.toolsets) === null || _a === void 0 ? void 0 : _a.wine);
            await wineVm.exec(installerPath, [], { env: { __COMPAT_LAYER: "RunAsInvoker" } });
        }`;

const newBlock = `        else {
            // ${MARKER} : extracteur pur JS d'abord (meme technique que la
            // branche Catalina), wine en repli seulement.
            try {
                await nsisUtil_1.UninstallerReader.exec(installerPath, uninstallerPath);
            }
            catch (e) {
                const wineVm = new WineVm_1.WineVmManager((_a = packager.config.toolsets) === null || _a === void 0 ? void 0 : _a.wine);
                await wineVm.exec(installerPath, [], { env: { __COMPAT_LAYER: "RunAsInvoker" } });
            }
        }`;

let src = fs.readFileSync(target, 'utf8');
if (src.includes(MARKER)) {
  console.log('patch deja present (idempotent) :', target);
  process.exit(0);
}
if (!src.includes(oldBlock)) {
  console.error('bloc wine introuvable dans NsisTarget.js — version d\'electron-builder inattendue');
  process.exit(1);
}
src = src.replace(oldBlock, newBlock);
fs.writeFileSync(target, src);
console.log('patch applique :', target);
